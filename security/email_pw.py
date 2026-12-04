import os
import resend

class EmailService:

    RESEND_API_KEY = os.getenv("RESEND_API_KEY")

    @staticmethod
    def send_password_reset(
        email: str,
        reset_link: str
    ):

        try:
            resend.api_key = EmailService.RESEND_API_KEY

            response = resend.Emails.send({
                "from": "support@fromadatasolutions.nl",
                "to": email,
                "subject": "Reset your password",
                "html": f"""
                    <h2>RAG Analyzer Pro</h2>

                    <p>
                    We received a request to reset your password.
                    </p>

                    <p>
                        <a href="{reset_link}">
                            Reset Password
                        </a>
                    </p>

                    <p>
                    This link expires in 1 hour.
                    </p>

                    <p>
                    If you did not request a password reset,
                    you can safely ignore this email.
                    </p>

                    <br>

                    <p>
                    Froma Data Solutions
                    </p>
                """
            })
            
            print("RESPONSE:", response)
        
        except Exception as e:
            print("Error sending email:", e)