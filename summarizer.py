from model_loader import load_summarizer

def summarize_text(text: str, 
                #    max_length: int = 150, 
                #    min_length: int = 30,
                   ) -> str:

    summarizer = load_summarizer()

    summary = summarizer(
        text,
        max_length=250,        # maximum summary length
        min_length=80,         # minimum summary length
        num_beams=4,           # better quality search
        length_penalty=2.0,    # longer summary prefer karega
        no_repeat_ngram_size=3,# repeated phrases avoid karega
        do_sample=False,       # stable output
        early_stopping=True
    )

    return summary[0]["summary_text"]