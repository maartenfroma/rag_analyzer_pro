import pandas as pd

import sys
from pathlib import Path


# Set up the root directory for the project and add it to the system path
ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


from rag_components.models import account
from rag_components.models.doc_data_model import DocData
from rag_components.models.chat_data_model import ChatData
from rag_components.db_manager.chat_repository import ChatRepository
from rag_components.db_manager.document_repository import DocumentRepository
from datetime import datetime

from rag_components.ai_assistants.gemini_ai_assistant import GeminiAssistant
from rag_components.core.rag_engine import RAGEngine
from rag_components.factories.processor_factory import ProcessorFactory
from rag_components.chat_exporter.main_exporter import MainExporter

from rag_components.db_manager.table_manager import DBCreateTable
from rag_components.db_manager.settings_db import SettingsDB

from rag_components.helpers.initialize_metrics_session import initialize_metrics_session

from rag_components.ai_assistants.prompts import QA_PROMPT, ANALYSIS_PROMPT, REPORT_PROMPT, DEEP_RESEARCH_PROMPT

from rag_components.services.report_services import ResearchReportService

from rag_components.ui_streamlit.pages.require_login import require_login

from rag_components.helpers.settings_implementation import ApplyAccountSettings

from dotenv import load_dotenv


import streamlit as st
import os


# Load environment variables from the .env file
load_dotenv()


#Set up the Streamlit page configuration and initialize the metrics session
st.set_page_config(page_title="RAG Analyzer Pro", layout="wide")

# Require login before accessing the app
account= require_login()
account_id = account.id

# Load user settings from the session state 

if "settings" not in st.session_state:
    st.session_state["settings"] = SettingsDB.get_settings_by_account_id(account_id)

# Apply account settings based on the loaded settings
settings = st.session_state["settings"]

# Initialize the ApplyAccountSettings instance with the loaded settings
app_settings = ApplyAccountSettings(
    dark_mode=settings.get("dark_mode", False),
    compact_mode=settings.get("compact_mode", False),
    model=settings.get("default_model"),
    temperature=settings.get("temperature", 0.7),
    max_chunks=settings.get("max_chunks", 5),
    reranking=settings.get("reranking", True),
    max_upload_size=settings.get("max_upload_size", 100),
    email_notifications=settings.get("email_notifications", True),
    upload_notifications=settings.get("upload_notifications", True),
    analysis_notifications=settings.get("analysis_notifications", True),
    system_notifications=settings.get("system_notifications", True)
)

# Apply all account settings to the Streamlit session and UI
app_settings.apply_all()

#======================CONSTANTS======================
    
# Search modes
SEARCH_MODES = ["Semantic", "Keyword"]
    
# Maximum allowed file sizes for video and audio uploads in megabytes
MAX_VIDEO_SIZE_MB = 500
MAX_AUDIO_SIZE_MB = 300
MAX_VIDEO_DURATION_MINUTES = 90


# Initialize the database only once per session
if "db_initialized" not in st.session_state:
    
    st.session_state["db_initialized"] = True
    
# Initialize the metrics session at startup
initialize_metrics_session()


############################STYLING#######################################
##########################################################################


st.markdown("""
<style>

div[data-testid="stMetric"] {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 20px;
}

div[data-testid="stMetric"] label {
    color: white !important;
}

div[data-testid="stMetricValue"] {
    color: white !important;
}

div[data-testid="stMetricDelta"] {
    color: white !important;
}

</style>
""", unsafe_allow_html=True)


############################MAIN LAYOUT###################################



col1, col2 = st.columns([8,1])

with col1:
    
        st.title("RAG Analyzer Pro")

        st.caption(
              "Enterprise document intelligence powered by RAG, semantic search and Gemini AI."
        )

        st.info(
            "📂 Upload documents • 🔎 Analyze content • 🤖 Generate insights • 📤 Export reports"
           )

# Reset button functionality for the uploader and metrics session
with col2:
    
    if st.button("🔄 Reset"):
        uploader_key = st.session_state.get("uploader_key", 0) + 1
        
        keys_to_keep={"authenticated",
                      "user",
                      "account",
                      "account_id",
                      "user_id",
                      "token",
                      "logged_in"}
        
        preserved = {
            k: v for k, v in st.session_state.items() if k in keys_to_keep
        }
        
        # Clear the current session state to reset all metrics and uploader keys
        #st.session_state.clear()
        
        # Preserve the keys specified in keys_to_keep before clearing the session state
        st.session_state.update(preserved)
        
        # Update the session state with the preserved keys and the new uploader key
        st.session_state["uploader_key"] = uploader_key
        
        # Delete all documents and chats from the repositories db   
        DocumentRepository.delete_by_account_id(account.id)
        ChatRepository.delete_by_account_id(account.id)
      
        # Preserve the uploader key after clearing the session state
        st.session_state["uploader_key"] = uploader_key
        
        # Reinitialize the metrics session after preserving the uploader key
        initialize_metrics_session()
        
        # Rerun the app to apply the reset and updated uploader key
        st.rerun()
    
# Get the documents and chats for the current account
# Returns the list of documents and chats for the current account
get_docs = DocumentRepository.get_by_account_id(account.id)
get_chats = ChatRepository.get_by_account_id(account.id)

# Count the number of documents uploaded this month for the current account
doc_count = DocumentRepository.count_this_month_by_account_id(account.id)
chat_count = len(get_chats)

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.metric(
        "📄 Documents",
        f"{doc_count} / {account.document_limit}"
    )

with m2:
    st.metric(
        "💬 Questions",
        f"{chat_count} / {account.question_limit}"
    )
    
with m3:
    st.metric(
        "📦 Chunks",
        f"{st.session_state.get('chunks', 0):,}"
    )

with m4:
    st.metric(
        "🤖 Model",
        "Gemini"
    )
    
st.divider()


# Retrieve the Google API key from environment variables
api_key = os.getenv("GOOGLE_API_KEY")   
if not api_key:
    raise KeyError("Google API key is not set.")

if "uploader_key" not in st.session_state:
    st.session_state["uploader_key"] = 0
    
# File uploader for various document and media types
uploaded_files = st.file_uploader("Choose files", [".pdf", ".docx", ".csv",
                                                   ".xlsx", ".mp3", ".wav", 
                                                   ".pptx", ".mp4"],
                                                   accept_multiple_files=True,
                                                   key=f"uploader_{st.session_state['uploader_key']}")


for uploaded_file in uploaded_files:

    file_size_mb = uploaded_file.size / (1024 * 1024)
    extension = Path(uploaded_file.name).suffix.lower()

    if extension == ".mp4" and file_size_mb > MAX_VIDEO_SIZE_MB:
        st.error(
            f"Video mag maximaal {MAX_VIDEO_SIZE_MB} MB zijn."
        )
        st.stop()

    if extension in [".mp3", ".wav"] and file_size_mb > MAX_AUDIO_SIZE_MB:
        st.error(
            f"Audio mag maximaal {MAX_AUDIO_SIZE_MB} MB zijn."
        )
        st.stop()
        
            
print("CREATING PROCESSORS")
processors=[]

# Check if any files have been uploaded and process them accordingly
for uploaded_file in uploaded_files:
    


    try:
        processors.append(ProcessorFactory.
                         create_processor(file_bytes=uploaded_file.getvalue(), 
                                        file_name=uploaded_file.name, 
                                        api_key=api_key))
    except ValueError as e:
        st.error(str(e))

if st.session_state.pop("upload_success", False):
    st.success("Upload successful!")
    

# Process the uploaded file using the appropriate processors
if processors and len(processors) > 0:
    
    # Calculate the remaining document slots for the current account
    existing_files = {doc[2] for doc in get_docs}
    new_files=[f.name for f in uploaded_files if f.name not in existing_files]
    remaining_docs=max(0, account.document_limit - len(get_docs))
    
    if len(new_files) > remaining_docs:
        st.error(f"You can only upload {remaining_docs} more document(s).")
        

    current_files = [f.name for f in uploaded_files]

    # Create a unique signature for the current set of uploaded files
    #This is for creating a unique signature to track the current set of uploaded files
    current_signature="|".join(current_files) 

    if (
       "current_signature" not in st.session_state
        or st.session_state["current_signature"] != current_signature
    ):

        with st.spinner("Documents are being processed..."):

            
            if "rag_engine" not in st.session_state:

                # Initialize the Gemini assistant and RAG engine
                temperature=app_settings.get_temperature()
                assistant = GeminiAssistant(temperature=temperature)

                # Create the RAG engine with the assistant
                st.session_state["rag_engine"] = RAGEngine(assistant=assistant)

            print("LOADING PROCESSORS")

            # Load the processors into the RAG engine and get the documents and chunks
            docs, chunks = st.session_state["rag_engine"].load_processors(processors)
            st.session_state["chunks"] = chunks

            
            
            for uploaded in uploaded_files:
    
                file_bytes=uploaded.getvalue()
            
                st.session_state["file_size"] = len(file_bytes)
            
                file_size = st.session_state["file_size"]
            
    
                doc=DocData(
                        account_id=account.id,  
                        file_name=uploaded.name,
                        file_size=file_size,
                        chunk_count=st.session_state.get("chunks", 0),
                        embedding_model=os.getenv("EMBEDDING_MODEL"),
                        status="processed"
                    )
            
                save_doc=DocumentRepository.save(doc)
            
            
            # Store the current file, documents, and chunks in the session state
            st.session_state["current_signature"] = current_signature   
            st.session_state["docs"] = docs
            st.session_state["chunks"] = chunks
            st.session_state["upload_success"] = True
            st.rerun()
            

# Display the RAG engine interface if it has been initialized
if "rag_engine" in st.session_state:

    question = st.text_input(
        "Ask a question to the RAG engine:"
    )

   
    col1, col2 = st.columns(2)

    with col1:

        analysis_mode = st.selectbox(
            "Mode",
            [
                "💬 Q&A",
                "📊 Analysis",
                "📑 Report",
                "🧪 Deep Research"
            ]
            )

    with col2:
        search_mode = st.selectbox(
            "Search Mode",
            [
                "⚡ Fast",
                "⚖️ Balanced",
                "🔎 Deep Analysis"
                 ]
              )
    # Adjust the number of documents to retrieve based on the analysis mode
    if analysis_mode == "💬 Q&A":

        k_map = {
            "⚡ Fast": 3,
            "⚖️ Balanced": 5,
            "🔎 Deep Analysis": 7,
        }

    elif analysis_mode == "📊 Analysis":

        k_map = {
            "⚡ Fast": 10,
            "⚖️ Balanced": 15,
            "🔎 Deep Analysis": 20,
        }

    elif analysis_mode == "📑 Report":

        k_map = {
            "⚡ Fast": 10,
            "⚖️ Balanced": 16,
            "🔎 Deep Analysis": 20,
        }

    elif analysis_mode == "🧪 Deep Research":

        k_map = {
            "⚡ Fast": 10,
            "⚖️ Balanced": 15,
            "🔎 Deep Analysis": 20,
        }


    k_setting=app_settings.get_max_chunks()
    k = min(k_map.get(search_mode), k_setting)

    
    
    if st.button("Submit Question") and question:
        
        if len(get_chats) >= account.question_limit:    
            st.error("You have reached the maximum number of questions allowed.")
            st.stop()

        with st.spinner(
            "Getting answer from RAG engine..."
        ):
            
            #MAKING PROMPT SELECTION BASED ON ANALYSIS MODE 
            
            if analysis_mode == "💬 Q&A":
                prompt = QA_PROMPT
                
            elif analysis_mode == "📊 Analysis":
                prompt = ANALYSIS_PROMPT
                
            elif analysis_mode == "📑 Report":
                prompt = REPORT_PROMPT
                
            elif analysis_mode == "🧪 Deep Research":
                            prompt = DEEP_RESEARCH_PROMPT
                            
            #===========PROMPT LOGIC==============
                
            # Retrieve the context for deep research mode
            if analysis_mode == "🧪 Deep Research":   
                
             
                
                                  
                # Get the assistant instance from the RAG engine
                assistant=st.session_state["rag_engine"].assistant

                # Creates object of ResearchReportService and generates the research report based on the question and context
                research_report = ResearchReportService(assistant)
                
                
           
                with st.status("Deep Research...", expanded=True) as status:
                    
                    status.write("Retrieving context...")
                    
                    # Retrieve the context from the RAG engine for the given question 
                    # and number of documents to retrieve
                    context=st.session_state["rag_engine"].retrieve_content(query=question, k=k)  

                    status.write("🤖 Research engine initialiseren")
  
                    
                    # Returns the generated research report as a string
                    answer = research_report.generate_report(question=question, context=context, status=status)
                    
                    st.session_state["rag_engine"].chat_history.append(
                        {
                            "query":question,
                            "response":answer
                        }
                    )
                    sources=[]
        
                    
                    status.update(label="✅ Research report completed", state="complete")
                
                
                
            else:
                answer,sources = st.session_state["rag_engine"].ask(question, k=k, prompt=prompt)
                
            
            
            # Create a new chat entry with the question, answer, and timestamp
            chat = ChatData(
                    account_id=account.id,  
                    question=question,
                    answer=answer,
                    created_at=datetime.now()
                )

            # Save the chat entry to the repository
            save_chat=ChatRepository.save(chat)
            st.rerun()
            
            
            with st.chat_message("assistant"):
                
                # Display the answer from the RAG engine
                st.write(answer)

            sources = st.session_state["rag_engine"].last_retrieved_docs

            with st.expander(
                f"📚 Sources Used ({len(sources)})"
            ):

                for idx, doc in enumerate(
                    sources[:5],
                    start=1
                ):

                    st.markdown(
                        f"### 📄 Source {idx}"
                    )

                    st.json(doc.metadata)

                    st.caption(
                        doc.page_content[:500] + "..."
                    )

                    st.divider()
                    

current_file_name="this_file"
if "rag_engine" in st.session_state:
    
    engine=st.session_state["rag_engine"]
    
    if hasattr(engine, "last_retrieved_docs") and engine.last_retrieved_docs:
        first_doc = engine.last_retrieved_docs[0]
        source = first_doc.metadata.get(f"file_name")
        current_file_name = st.session_state.get("current_file_name", "this_file")
        if source:
            current_file_name = (
                str(source).split("/")[-1].split("\\")[-1].rsplit(".", 1)[0]
            )
        st.session_state["current_file_name"] = current_file_name
        
    # Retrieve the chat history from the RAG engine
    chat_history = st.session_state["rag_engine"].get_chat_history()

    
    
    # Display the chat history in the chat interface
    for entry in chat_history:
        
        with st.chat_message("user"):
            st.write(entry['query'])
            
        with st.chat_message("assistant"):
            st.write(entry['response'])
            
    if chat_history:
        
        st.write(f"Chat history length: {len(chat_history)}")
        
        df=pd.DataFrame(chat_history)
        
        st.divider()
        
        st.subheader("📤 Export Chat History")
        
    
        format_map = {
            "📄 PDF": "pdf",
            "📊 Excel": "excel",
            "📋 JSON": "json",
            "📝 DOCX": "docx",
            "📑 CSV": "csv"
        }
        
        extension_map = {
            "pdf": "pdf",
            "excel": "xlsx",
            "json": "json",
            "docx": "docx",
            "csv": "csv"
        }
        
        export_format = st.selectbox(
            "📤 Export Format",
            list(format_map.keys())
                )
        
        selected_format = format_map[export_format]
        
   
         # Export the chat history for the current question and answer
        export_chat_history = MainExporter.export(
            selected_format,
            chat_history=chat_history,
            doc_title=st.session_state.get("current_file_name"),
            chunk_count=st.session_state.get("chunks"),
            file_size=st.session_state.get("file_size")
        
        )
      
            
        current_date = datetime.now().strftime("%Y-%m-%d")
            
            
        st.download_button(
            "Download",
            data=export_chat_history,
            file_name=f"{st.session_state.get('current_file_name')}_{current_date}.{extension_map[selected_format]}"
        )




