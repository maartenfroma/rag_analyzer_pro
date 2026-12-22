import os
import logging
import stripe
from fastapi import FastAPI, Request, HTTPException
from dotenv import load_dotenv
from rag_components.db_manager.account_db import AccountDB
from rag_components.helpers.stripe_plan_helper import (TIER_LIMITS, VALID_SUBSCRIPTION_STATUSES, VALID_SUBSCRIPTION_TIERS, ACCESS_GRANTING_STATUSES)


load_dotenv()
logging.basicConfig(level=logging.INFO)

# Initialiseer Stripe en laad de webhook secret uit de omgevingsvariabelen
# Dit zorgt ervoor dat we Stripe API-aanroepen kunnen doen en webhooks kunnen verifiëren
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

# Koppel jouw nieuwe Stripe Price ID's aan de juiste tier
PRICE_TO_TIER = {
    os.getenv("STRIPE_STARTER_PRICE_ID"): "starter",
    os.getenv("STRIPE_PRO_PRICE_ID"): "pro",
    os.getenv("STRIPE_BUSINESS_PRICE_ID"): "business",
}

# Initialiseer de FastAPI-app
app = FastAPI()


# Haal de tier en factuurlimiet op basis van een Stripe-abonnement
# Geeft een tuple terug met (tier, factuurlimiet)
def get_tier_from_subscription(subscription_id: str) -> tuple[str, int]:
    """Haal het abonnement op bij Stripe om de juiste tier en factuurlimiet te bepalen."""
    sub = stripe.Subscription.retrieve(subscription_id)
    price_id = sub["items"]["data"][0]["price"]["id"]
    tier = PRICE_TO_TIER.get(price_id, "starter")
    doc_limit = TIER_LIMITS.get(tier, {}).get("documents", 5)
    question_limit = TIER_LIMITS.get(tier, {}).get("questions", 20)
    
    logging.info(f"Retrieved subscription {subscription_id}: tier={tier}, doc_limit={doc_limit}, question_limit={question_limit}")
    # Log de opgehaalde tier en factuurlimiet voor debugging doeleinden
    return tier, doc_limit, question_limit

# Haal het abonnement-ID op uit de webhook data, inclusief nested parent objecten indien aanwezig
def extract_subscription_id(data: dict) -> str | None:
    
    # Probeer eerst het abonnement-ID direct uit de data te halen
    # Returns het abonnement-ID als string, of None als het niet gevonden wordt
    return (
        data.get("subscription")
        or (data.get("parent") or {}).get("subscription_details", {}).get("subscription")
    )


# Stripe webhook endpoint voor het afhandelen van verschillende events zoals checkout 
# session completion, invoice paid en invoice payment failed
# Dit endpoint wordt aangeroepen door Stripe wanneer een van deze events plaatsvindt. 
# We gebruiken het om de abonnementsstatus en factuurlimieten in onze database bij te werken.

@app.post("/stripe/webhook")
async def stripe_webhook(request: Request):
    
    # Log de binnenkomende webhook payload voor debugging doeleinden
    
    payload = await request.body()
    
    # Verifieer de webhook handtekening om te zorgen dat het verzoek echt van Stripe komt
    sig_header = request.headers.get("stripe-signature")

    # Haal de Stripe-signature header op uit het verzoek
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, WEBHOOK_SECRET)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    # Log het type event en de bijbehorende data voor debugging doeleinden
    event_type = event["type"]
    data = event["data"]["object"]

    account_db = AccountDB()

    # Verwerk het event op basis van het type
    try:
        # 1. EERSTE BETALING VIA PAYMENT LINK
        if event_type == "checkout.session.completed":
            
            # Haal het e-mailadres, de klant-ID en het abonnement-ID op uit de webhook data
            email = (
                data.get("customer_details", {}).get("email")
                or data.get("customer_email")
            )
            
            # Controleer of zowel het e-mailadres als het abonnement-ID aanwezig zijn voordat
            # we de database bijwerken
            
            customer_id = data.get("customer")
            subscription_id = data.get("subscription")

            if email and subscription_id:
                
                # Werk de database bij met de nieuwe abonnementsinformatie
                tier, doc_limit, question_limit = get_tier_from_subscription(subscription_id)
                
                # Bepaal het abonnementsniveau en de factuurlimiet op basis van het 
                # abonnement-ID
                
                updated = account_db.update_subscription_by_email(
                    email=email,
                    subscription_tier=tier,
                    invoice_limit=limit,
                    subscription_status="active",
                    stripe_customer_id=customer_id,
                    stripe_subscription_id=subscription_id,
                )
                logging.info(f"checkout.session.completed ({email} -> {tier}): updated={updated}")

        # 2. MAANDELIJKSE VERLENGING (OF UPGRADE) SUCCESVOL BETAALD
        elif event_type == "invoice.paid":
            subscription_id = data.get("subscription")
            customer_id = data.get("customer")

            # Controleer of het abonnement-ID aanwezig is voordat we de database bijwerken
            if subscription_id:
                
                # Werk de database bij met de nieuwe abonnementsinformatie op basis van het abonnement-ID
                tier, limit = get_tier_from_subscription(subscription_id)
                
                # Bepaal het abonnementsniveau en de factuurlimiet op basis van het abonnement-ID
                updated = account_db.update_subscription_by_stripe_id(
                    stripe_subscription_id=subscription_id,
                    subscription_tier=tier,
                    invoice_limit=limit,
                    subscription_status="active",
                    stripe_customer_id=customer_id,
                )
                logging.info(f"invoice.paid ({subscription_id} -> {tier}): updated={updated}")

        # 3. MAANDELIJKSE BETALING MISLUKT
        elif event_type == "invoice.payment_failed":
            
            # Haal het abonnement-ID en de klant-ID op uit de webhook data
            subscription_id = data.get("subscription")
            customer_id = data.get("customer")

            if subscription_id:
                
                # Bepaal het abonnementsniveau en de factuurlimiet op basis van het abonnement-ID   
                tier, limit = get_tier_from_subscription(subscription_id)
                
                # Werk de database bij met de nieuwe abonnementsinformatie op basis van het abonnement-ID
                updated = account_db.update_subscription_by_stripe_id(
                    stripe_subscription_id=subscription_id,
                    subscription_tier=tier,
                    invoice_limit=limit,
                    subscription_status="past_due",
                    stripe_customer_id=customer_id,
                )
                logging.info(f"invoice.payment_failed ({subscription_id}): updated={updated}")

        # 4. ABONNEMENT STOPGEZET / VERLOPEN
        elif event_type == "customer.subscription.deleted":
            
            # Haal het abonnement-ID en de klant-ID op uit de webhook data
            subscription_id = data.get("id")
            customer_id = data.get("customer")

            if subscription_id:
                # Werk de database bij met de nieuwe abonnementsinformatie op basis van het abonnement-ID
                updated = account_db.update_subscription_by_stripe_id(
                    stripe_subscription_id=subscription_id,
                    subscription_tier="free",
                    invoice_limit=5,
                    subscription_status="canceled",
                    stripe_customer_id=customer_id,
                )
                logging.info(f"customer.subscription.deleted ({subscription_id}): updated={updated}")

        # ABONNEMENT BIJGEWERKT / GEWIJZIGD
        elif event_type=="customer.subscription.updated":
            # Haal het abonnement-ID en de klant-ID op uit de webhook data
            subscription_id = data.get("id")
            customer_id = data.get("customer")
            status = data.get("status")

            if subscription_id:
                # Bepaal het abonnementsniveau en de factuurlimiet op basis van het abonnement-ID   
                tier, limit = get_tier_from_subscription(subscription_id)

                # Werk de database bij met de nieuwe abonnementsinformatie op basis van het abonnement-ID
                updated = account_db.update_subscription_by_stripe_id(
                    stripe_subscription_id=subscription_id,
                    subscription_tier=tier,
                    invoice_limit=limit,
                    subscription_status=status,
                    stripe_customer_id=customer_id,
                )
                logging.info(f"customer.subscription.updated ({subscription_id}): updated={updated}")   
    finally:
        account_db.close()

    # Sluit de databaseverbinding en retourneer een successtatus
    # Return type is dict with a "status" key indicating the success of the operation
    
    return {"status": "success"}