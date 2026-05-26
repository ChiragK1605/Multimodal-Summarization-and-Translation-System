import os
import torch
from transformers import pipeline
import streamlit as st

torch.set_num_threads(4)

os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_DATASETS_OFFLINE"] = "1"


@st.cache_resource
def load_summarizer():
    summarizer = pipeline(
        task="summarization",
        model="facebook/bart-large-cnn",
        local_files_only=True
    )

    # 🔥 REMOVE injected params from pipeline
    if hasattr(summarizer, "_forward_params"):
        summarizer._forward_params.pop("local_files_only", None)

    if hasattr(summarizer, "_preprocess_params"):
        summarizer._preprocess_params.pop("local_files_only", None)

    if hasattr(summarizer.model, "generation_config"):
        if hasattr(summarizer.model.generation_config, "local_files_only"):
            delattr(summarizer.model.generation_config, "local_files_only")

    return summarizer
