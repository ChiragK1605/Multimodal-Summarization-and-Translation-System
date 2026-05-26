def chunk_text(text:str,chunk_size:int=2000,overlap:int=200)->list:
    chunks=[]
    start=0
    text_length=len(text)
    while start<text_length:
        end=min(start+chunk_size,text_length)
        chunk=text[start:end]
        chunks.append(chunk)
        start+=chunk_size-overlap

        if start<0:
            start=0
    
    return chunks

def chunked_summarize(text:str,summarize_func,max_chunk_size:int=2000)->str:
    text_chunks=chunk_text(text,chunk_size=max_chunk_size,overlap=200)
    partial_summaries=[summarize_func(chunk) for chunk in text_chunks]
    combined_summary_input=" ".join(partial_summaries)
    final_summary=summarize_func(combined_summary_input)
    return final_summary



language_mapping={
    "English": "en",
    "Hindi": "hi",
    "Urdu": "ur",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru",
    "Chinese": "zh-CN",
    "Japanese": "ja",
    "Korean": "ko",
    "Arabic": "ar",
    "Turkish": "tr",
    "Dutch": "nl",
    "Polish": "pl",
    "Thai": "th",
    "Indonesian": "id",
    "Vietnamese": "vi",
    "Swedish": "sv",
    "Greek": "el",
    "Hebrew": "he",
    "Malay": "ms",
    "Romanian": "ro",
    "Hungarian": "hu",
    "Czech": "cs",
    "Danish": "da",
    "Finnish": "fi",
    "Norwegian": "no",
    "Bengali": "bn",
    "Tamil": "ta",
    "Telugu": "te"
}
   