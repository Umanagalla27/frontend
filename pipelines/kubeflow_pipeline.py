from kfp import dsl 
 
@dsl.pipeline(name="chatbot-training-pipeline") 
def pipeline(): 
 
    ingest = dsl.ContainerOp( 
        name="data-ingestion", 
        image="chatbot:latest", 
        command=["python", "src/ingestion.py"] 
    ) 
 
    embed = dsl.ContainerOp( 
        name="embedding", 
        image="chatbot:latest", 
        command=["python", "src/embedding.py"] 
    ) 
 
    ingest.after(embed) 
