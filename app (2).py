import random
import re

def train_markov_chain(text, state_size=2):
    """
    Trains a Markov Chain model on the input text.
    state_size determines how many words the model looks back to predict the next word.
    """
    # Clean and split the text into individual words
    words = re.findall(r"[\w']+|[.,!?;]", text.lower())
    
    model = {}
    
    # Loop through the words and build the transitions
    for i in range(len(words) - state_size):
        state = tuple(words[i:i + state_size])
        next_word = words[i + state_size]
        
        if state not in model:
            model[state] = []
        model[state].append(next_word)
        
    return model, words

def generate_text(model, words, state_size=2, max_words=50):
    """Generates text using the trained Markov Chain model."""
    if not model:
        return "Please provide a longer training text."
        
    # Pick a random starting point (state) from the text
    start_idx = random.randint(0, len(words) - state_size - 1)
    state = tuple(words[start_idx:start_idx + state_size])
    
    output = list(state)
    
    for _ in range(max_words - state_size):
        if state in model:
            next_word = random.choice(model[state])
            output.append(next_word)
            state = tuple(output[-state_size:])
        else:
            # If we hit a dead end, pick a new random state
            break
            
    # Clean up spacing around punctuation for presentation
    generated_text = " ".join(output)
    generated_text = re.sub(r'\s+([.,!?;])', r'\1', generated_text)
    return generated_text.capitalize()

import gradio as gr

def web_interface(training_data, state_size, max_words):
    # Ensure state_size is an integer
    state_size = int(state_size)
    max_words = int(max_words)
    
    if len(training_data.strip()) < 20:
        return "Error: Please provide a longer sample text to train the model effectively."
        
    # Train and generate
    model, words = train_markov_chain(training_data, state_size)
    result = generate_text(model, words, state_size, max_words)
    return result

# Sample text to pre-populate the website for easy testing
default_text = (
    "The quick brown fox jumps over the lazy dog. The lazy dog slept all day while "
    "the quick brown fox kept running around. Running is a great exercise for foxes "
    "and dogs alike, though the lazy dog prefers sleeping on the porch."
)

# Design the UI Layout
with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 📝 Markov Chain Text Generator")
    gr.Markdown("Paste a large sample of text, and this AI website will generate realistic-looking new sentences based on the patterns it detects!")
    
    with gr.Row():
        with gr.Column():
            input_text = gr.Textbox(
                label="Training Text (The more text you paste, the better!)", 
                value=default_text, 
                lines=8
            )
            state_size_slider = gr.Slider(
                minimum=1, maximum=4, step=1, value=2, 
                label="State Size (Higher = more coherent, Lower = more random)"
            )
            length_slider = gr.Slider(
                minimum=10, maximum=200, step=5, value=50, 
                label="Max Words to Generate"
            )
            generate_btn = gr.Button("Generate Text", variant="primary")
            
        with gr.Column():
            output_text = gr.Textbox(label="Generated Output", lines=10, interactive=False)
            
    # Connect the button click to our function
    generate_btn.click(
        fn=web_interface, 
        inputs=[input_text, state_size_slider, length_slider], 
        outputs=output_text
    )

# Launch the app! Setting share=True creates a public web link
demo.launch()