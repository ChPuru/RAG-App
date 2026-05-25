def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    # A simple but robust sentence-aware chunker
    sentences = text.replace("\n", " ").split(". ")
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        sentence = sentence.strip() + ". "
        if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            # create overlap from end of current_chunk
            overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
            # snap to the nearest space
            overlap_text = overlap_text[overlap_text.find(" ")+1:] if " " in overlap_text else overlap_text
            current_chunk = overlap_text + sentence
        else:
            current_chunk += sentence
            
    if current_chunk:
        chunks.append(current_chunk.strip())
        
    return chunks
