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

import nest_asyncio  # noqa: E402
nest_asyncio.apply()
from dotenv import load_dotenv
load_dotenv()
os.environ['OPENAI_API_KEY'] =os.getenv("OPEN_AI_KEY")
# Function to extract text from PDF and split into chunks
# Function to extract text from PDF and split into chunks
def extract_text_and_split(pdf_path, chunk_size=500):
    # Open the PDF file
    with open(pdf_path, 'rb') as file:
        # Create a PDF reader object
        pdf_reader = PyPDF2.PdfReader(file)
        
        # Initialize a list to hold chunks of text
        text_chunks = []
        
        # Extract text from each page
        full_text = ""
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            full_text += page.extract_text()
        
        # Split the full text into chunks
        for i in range(0, len(full_text), chunk_size):
            text_chunks.append(full_text[i:i + chunk_size])
        
        return text_chunks

#####getting responce as a string
def get_response_string(response):
    response_txt = response["result"]
    formatted_response = []
    for chunk in response_txt.split("\n"):
        if not chunk:
            formatted_response.append("")
            continue
        formatted_response.append("\n".join(textwrap.wrap(chunk, 100, break_long_words=False)))
    return "\n".join(formatted_response)

#####  documents from chunks

def create_documents_from_chunks(chunks):
    return [Document(page_content=chunk) for chunk in chunks]

#####  setiing up database

def setup_database(docs, embeddings):
    # Initial database path
    db_path = "./db"
    i = 1

    # Loop to find a unique db_path that doesn't exist
    while os.path.exists(db_path):
        # Increment the path with the current value of i
        db_path = f"./db_{i}"
        i += 1

    # Once a unique path is found, create the database
    qdrant = Qdrant.from_documents(
        docs,
        embeddings,
        path=db_path,
        collection_name="document_embeddings",
    )

    return qdrant


#####responce to word file
def markdown_to_docx(markdown_text,file_name):
    from docx import Document
    import re
    # Create a new Document
    doc = Document()
    #file_name=file_name

    # Split the string into lines
    lines = markdown_text.split('\n')

    for line in lines:
        if line.startswith('# '):  # Main Heading
            doc.add_heading(line[2:], level=1)
        elif line.startswith('## '):  # Subheading
            doc.add_heading(line[3:], level=2)
        elif line.startswith('### '):  # Sub-subheading
            doc.add_heading(line[4:], level=3)
        elif line:  # Regular paragraph
            doc.add_paragraph(line)

    # Save the document# Loop to find a unique db_path that doesn't exist
    output_path=f"output_docs\scope for {file_name}.docx"
  

    doc.save(output_path)



###rag pipeline
##data--->chhunks--->doc---->embediiings------qa retrival
##credentials

##Analyze(path,embediings){
# chunks=extract_text_and_split(path)
# create_documents_from_chunks(chunks):
# docs = create_documents_from_chunks(chunks)
# quadrant=setup_database(docs, embeddings):
# 
# 
# def qaretrival(qudrant);
# propmt=
# 
#call def  gen_report(prompt,quadrant):
# responce=qa.invoke("""prompt""")
# 
# 
# inital_report=get_responce_string(responce)
# print(markdown(initial_report))\\
# 
# save orfeedback
# if save is clicked
# call def save(path):
# file_name = os.path.splitext(os.path.basename(pdf_path))[0]
# markdown_to_docx(inital_report,file_name)
# 
# 
#  
#prompt=prompt+feedback
#click ---->gen report() 
# 
#   
# ###





def display_report(responce):
    inital_report=get_response_string(responce)##
    
    return  inital_report

def get_report(prompt,qa,path_name):
    feedback=""""""
    response=qa.invoke(prompt)
    report=display_report(responce=response)
    
    prompt=prompt+"\n "+feedback
    return report
    ##if save button is pressed markdown_to_docx(report)-----> save button
    ## if user types feed back and presses enter :
    ##
    #prompt=prompt_text+feedback ---> get_report(prompt,qa,path_name) and the futnctions get called again
    #

    



def Analyize_doc(path_docs,embeddings_):
    chunks = extract_text_and_split(path_docs, chunk_size=1000)
    docs= create_documents_from_chunks(chunks)
    qdrant = setup_database(docs, embeddings_)

    return qdrant




# Example usage
#                    maain start
import nltk
nltk.download('averaged_perceptron_tagger')
embeddings = FastEmbedEmbeddings(model_name="BAAI/bge-base-en-v1.5")

os.environ['OPENAI_API_KEY'] = os.getenv("OPEN_AI_KEY")




query = """
As a professional home inspector, review the attached house inspection report and identify any issues that could impact the property's resale value. Your focus should be on the following key areas: Roofing & Gutters, Masonry Work & Chimney, Appliances, Plumbing, Electrical Work, HVAC systems, Miscellaneous & Carpentry, and Landscaping. 

For each area, provide:
1. A detailed description of any identified issues or potential risks.
2. The severity of the risk and how it could affect the safety, functionality, or marketability of the property.
3. Specific recommendations for repairs, maintenance, or mitigation strategies to address each issue.

Pay special attention to:
- Roofing integrity, including signs of leaks or aging materials.
- Structural concerns in masonry work and the chimney.
- Appliance functionality and any signs of wear or outdated models.
- Plumbing issues such as leaks, water pressure, and signs of corrosion.
- Electrical system concerns, including outdated wiring or potential fire hazards.
- HVAC system performance and signs of inefficiency or needed maintenance.
- Miscellaneous carpentry issues like wood rot, door and window alignment, and flooring condition.
- Landscaping concerns such as drainage problems, soil erosion, and tree root damage.

Ensure that your analysis is thorough, precise, and provides actionable insights to facilitate a successful property resale.
"""
#similar_docs = qdrant.similarity_search_with_score(query)
#%%time
#retriever = qdrant.as_retriever(search_kwargs={"k": 10})
#retrieved_docs = retriever.invoke(query)
#llm = ChatGroq(temperature=0, model_name="llama3-70b-8192")#define in  main







# Define the template
prompt_template = """
As a home inspector, your task is to review the provided document and identify any issues that need to be addressed to facilitate the resale of the house. Specifically, inspect the following areas for potential repairs: Roofing & Gutters, Masonry Work & Chimney, Appliances, Plumbing, Electrical Work, HVAC, Miscellaneous & Carpentry, and Landscaping. 

Additionally, create a detailed risk management plan that includes the following:
- A list of risk areas.
- Descriptions of each risk.
- Corresponding mitigation strategies.

Context: {context}

Based on the provided information, answer the following question:
Question: {question}

Provide a precise and structured answer, clearly identifying the issues, tasks, and risk management strategies. Include any additional specific issues if they are present, such as:
- Heavy wear and damaged shingles on the roof.
- Debris in gutters.
- Loose handrail and missing handrail.
- Pillar leaning.
- Trees overhanging the roof.
- Downspout drains near the foundation.

Be thorough yet succinct, and ensure that the response is properly formatted for easy reading.
"""

# Create the PromptTemplate
prompt = PromptTemplate(
    template=prompt_template,
    input_variables=["context", "question"]
)

# Example usage with the context and question you would provide:
context = """As a home inspector, please review this document and identify any issues that need to be addressed to
facilitate the resale of the house. Specifically, inspect the following areas for potential repairs: Roofing & Gutters,
Masonry Work & Chimney, Appliances, Plumbing, Electrical Work, HVAC, Miscellaneous & Carpentry, and Landscaping. Additionally
,create a risk management plan that includes a list of risk areas,
descriptions of each risk, and corresponding mitigation strategies deliver key deliverables such as the Demo & Cleanout; Mechanicals;
Electricals & Appliances; Carpentry; Roofing, Gutters, Chimney & Masonry Works; Flooring & Cabinets; Drywall, Ceiling & Painting; Miscellaneous and Landscaping.
 include a risk management plan with specific risk areas and mitigation strategies,
explicitly mention a risk management plan but includes detailed descriptions of tasks that align with managing potential risks.
 identify immediate issues that need to be addressed, includes additional specific issues if and only if  they are present for example
Heavy wear and damaged shingles on the roof.
Debris in gutters.
Loose handrail and missing handrail.
Pillar leaning.
Trees overhanging the roof.
Downspout drains near the foundation.

Try to be precise while answering the questions
write the report in markdown manner
try to be concise
must specify name of house on top of report"""
question = """What  repairs are necessary to ensure the property is ready for resale?"""

# Generate the prompt


#####llm


prompt_text="""As a home inspector, please review this document and identify any issues that need to be addressed to
facilitate the resale of the house. Specifically, inspect the following areas for potential repairs or replace : Roofing & Gutters,
Masonry Work & Chimney, Appliances, Plumbing, Electrical Work, HVAC, Miscellaneous & Carpentry, and Landscaping. Additionally any other areas which i needs to be replaced or repair

,create a risk management plan that includes a list of risk areas,
descriptions of each risk, and corresponding mitigation strategies deliver key deliverables such as the Demo & Cleanout; Mechanicals;
Electricals & Appliances; Carpentry; Roofing, Gutters, Chimney & Masonry Works; Flooring & Cabinets; Drywall, Ceiling & Painting; Miscellaneous and Landscaping.
 include a risk management plan with specific risk areas and mitigation strategies,
explicitly mention a risk management plan but includes detailed descriptions of tasks that align with managing potential risks.
 identify immediate issues that need to be addressed, includes additional specific issues if they are present for example:
Heavy wear and damaged shingles on the roof.
Debris in gutters.
Loose handrail and missing handrail.
Pillar leaning.
Trees overhanging the roof.
Downspout drains near the foundation...etc

Try to be precise while answering the questions

inlist every issue that needs to be replaced or repair
just write repair or replace in front of issue/potential risk
write the report in markdown manner
use bullet points approach to addresr risk managment plan
try to be concise
must specify name of house on top of report
add these in  every report:
Painting
1. Walls:
- Paint all interior walls in every room.
2. Ceilings:
- Paint all ceilings in every room with flat white
3. Trim:
- Paint all trims in every room with white semi-gloss paint.



Flooring
1. Luxury Vinyl Plank (LVP):
- Install LVP in all bathrooms and the kitchen
2. Carpet:
- Install carpet in all bedrooms, the living room, and the dining room.



Lighting
1. Light Fixtures:
- Replace all existing light fixtures.



Electrical
1. Outlets and Switches:
- Replace all outlets and switches throughout the house with new ones.



Window Treatments
1. Blinds:
- Install new blinds on all windows.



Hardware

1. Doors:

- Replace all interior and exterior door hardware, including knobs, handles, and hinges.
2. Cabinets:

- Replace all cabinet hardware in the kitchen and bathrooms, including knobs, handles, and hinges."



"""
####################################   mian end






#########################appp

import streamlit as st
from pathlib import Path

# Set up the Streamlit page
st.set_page_config(page_title="House Inspection Report Analyzer", layout="centered")

# Initialize session state variables
if 'pdf_path' not in st.session_state:
    st.session_state['pdf_path'] = None
if 'qdrant' not in st.session_state:
    st.session_state['qdrant'] = None
if 'report' not in st.session_state:
    st.session_state['report'] = None
if 'prompt' not in st.session_state:
    st.session_state['prompt'] =None
if 'qa' not in st.session_state:
    st.session_state['qa'] = None

# Title and instructions
st.title("House Inspection Report Analyzer")
st.write("Upload a PDF house inspection report, analyze it, and generate a detailed report.")

# File uploader
uploaded_file = st.file_uploader("Upload a PDF House Inspection Report", type="pdf")

if uploaded_file is not None:
    # Save uploaded file
    pdf_path = Path(uploaded_file.name)
    with open(pdf_path, 'wb') as f:
        f.write(uploaded_file.getbuffer())
    st.session_state['pdf_path'] = pdf_path
    st.success(f"PDF '{uploaded_file.name}' uploaded successfully.")

    # Show Analyze button after upload
    if st.button("Analyze"):
        # Initialize embeddings and analysis
        try:
            embeddings = FastEmbedEmbeddings(model_name="BAAI/bge-base-en-v1.5")
            qdrant = Analyize_doc(st.session_state['pdf_path'], embeddings)
            st.session_state['qdrant'] = qdrant
            st.success("Analysis complete. You can now generate the report.")
        except Exception as e:
            st.error(f"Error during analysis: {str(e)}")

# Show Generate Report button if analysis is done
if st.session_state['qdrant'] is not None:
    if st.button("Generate Report"):
        # Initialize QA and retrieve the report
        try:
            st.session_state['prompt'] = prompt_text
            qa = RetrievalQA.from_chain_type(
                llm=OpenAI(model_name="gpt-4o-mini", temperature=0.7),
                chain_type="stuff",
                retriever=st.session_state['qdrant'].as_retriever(search_kwargs={"k": 14}),
                return_source_documents=True
            )
            st.session_state['qa'] = qa

            st.session_state['report'] = get_report(
                prompt=st.session_state['prompt'],
                qa=st.session_state['qa'],
                path_name=st.session_state['pdf_path'].stem
            )
            st.markdown(st.session_state['report'])
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")

# Show Save Report button if the report is generated
if st.session_state['report'] is not None:
    if st.button("Save Report"):
        try:
            markdown_to_docx(st.session_state['report'], st.session_state['pdf_path'].stem)
            st.success(f"Report saved as 'output_docs/scope for {st.session_state['pdf_path'].stem}.docx'")
        except Exception as e:
            st.error(f"Error saving report: {str(e)}")

# Chat input for improving the report
if st.session_state['qa'] is not None and st.session_state['report'] is not None:
    user_feedback = st.text_input("Provide additional feedback or improvements:")

    if user_feedback:
        st.session_state['prompt'] += f"\n{user_feedback}"
        try:
            st.session_state['report'] = get_report(
                prompt=st.session_state['prompt'],
                qa=st.session_state['qa'],
                path_name=st.session_state['pdf_path'].stem
            )
            st.markdown(st.session_state['report'])
        except Exception as e:
            st.error(f"Error updating report: {str(e)}")
