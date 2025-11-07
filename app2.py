
import os
import textwrap
from pathlib import Path
from langchain import OpenAI

#from google.colab import userdata
from IPython.display import Markdown
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import FlashrankRerank
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Qdrant
from langchain_community.document_loaders import UnstructuredMarkdownLoader
from langchain_community.embeddings.fastembed import FastEmbedEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_community.document_loaders import PyPDFLoader
import textwrap
import PyPDF2


from bs4 import BeautifulSoup
from langchain.schema import Document
import shutil
import pickle
import nest_asyncio  # noqa: E402
nest_asyncio.apply()
from dotenv import load_dotenv
load_dotenv()



import os
import gradio as gr
from pathlib import Path
from utilis import (
    extract_text_and_split,
    create_documents_from_chunks,
    setup_database,
    get_report,
    markdown_to_docx,
    Analyize_doc,
    display_report,
)

# Function to handle the entire workflow
def analyze_pdf(uploaded_file, feedback=None):
    try:
        # Save the uploaded file
        pdf_path = Path(uploaded_file.name)
        with open(pdf_path, 'wb') as f:
            f.write(uploaded_file.read())

        # Perform analysis
        embeddings = FastEmbedEmbeddings(model_name="BAAI/bge-base-en-v1.5")
        qdrant = Analyize_doc(pdf_path, embeddings)

        # Initialize prompt and QA chain
        prompt = """
        As a home inspector, please review this document and identify any issues that need to be addressed to
        facilitate the resale of the house. Specifically, inspect the following areas for potential repairs or replace : Roofing & Gutters,
        Masonry Work & Chimney, Appliances, Plumbing, Electrical Work, HVAC, Miscellaneous & Carpentry, and Landscaping. Additionally any other areas which i needs to be replaced or repair.
        """
        if feedback:
            prompt += f"\n{feedback}"

        qa = RetrievalQA.from_chain_type(
            llm=OpenAI(model_name="gpt-4o-mini", temperature=0.7),
            chain_type="stuff",
            retriever=qdrant.as_retriever(search_kwargs={"k": 14}),
            return_source_documents=True
        )

        # Generate report
        report = get_report(prompt=prompt, qa=qa, path_name=pdf_path.stem)
        return report, pdf_path.stem

    except Exception as e:
        return f"Error: {str(e)}", None

# Function to save report as DOCX
def save_report(report, file_name):
    try:
        markdown_to_docx(report, file_name)
        return f"Report saved as 'output_docs/scope for {file_name}.docx'"
    except Exception as e:
        return f"Error: {str(e)}"

# Gradio interface components
with gr.Blocks() as demo:
    gr.Markdown("# House Inspection Report Analyzer")
    
    with gr.Row():
        with gr.Column():
            pdf_input = gr.File(label="Upload a PDF House Inspection Report", type="file")
            feedback_input = gr.Textbox(label="Provide additional feedback or improvements (optional):", lines=3)
            analyze_button = gr.Button("Analyze and Generate Report")
            report_output = gr.Textbox(label="Generated Report", interactive=False, lines=10)
            save_button = gr.Button("Save Report")
            save_output = gr.Textbox(label="Save Status", interactive=False)
        
    # Define interactions
    analyze_button.click(analyze_pdf, inputs=[pdf_input, feedback_input], outputs=[report_output, save_output])
    save_button.click(save_report, inputs=[report_output, save_output], outputs=save_output)

# Launch the Gradio app
demo.launch()
