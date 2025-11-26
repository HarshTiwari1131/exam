import base64
import sys
import os
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize OpenAI client
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY not found in environment variables or .env file")

client = OpenAI(api_key=api_key)

try:
    import fitz  # PyMuPDF
    HAS_PDF_SUPPORT = True
except ImportError:
    HAS_PDF_SUPPORT = False


def convert_pdf_to_image(pdf_path: str) -> str:
    """
    Convert PDF to PNG image for processing using PyMuPDF.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Path to the converted PNG image
    """
    if not HAS_PDF_SUPPORT:
        raise ImportError("PyMuPDF is required for PDF support. Install with: pip install PyMuPDF")
    
    print(f"Converting PDF to image: {pdf_path}")
    pdf_path = Path(pdf_path)
    output_path = pdf_path.parent / f"{pdf_path.stem}_converted.png"
    
    try:
        # Open PDF and render first page
        pdf_document = fitz.open(pdf_path)
        first_page = pdf_document[0]
        
        # Render page to image with good quality
        pix = first_page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        pix.save(output_path)
        pdf_document.close()
        
        print(f"✅ PDF converted to: {output_path}")
        return str(output_path)
    except Exception as e:
        raise ValueError(f"Could not convert PDF: {pdf_path}. Error: {str(e)}")


def encode_image_to_base64(image_path: str) -> str:
    """
    Convert an image file to base64 encoding. Handles PDF and image files.
    
    Args:
        image_path: Path to the image or PDF file
        
    Returns:
        Base64 encoded string of the image
    """
    image_path_obj = Path(image_path)
    
    # Convert PDF to image if needed
    if image_path_obj.suffix.lower() == ".pdf":
        image_path = convert_pdf_to_image(image_path)
        image_path_obj = Path(image_path)
    
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def get_image_media_type(image_path: str) -> str:
    """
    Determine the media type of an image based on file extension.
    
    Args:
        image_path: Path to the image file
        
    Returns:
        Media type string (e.g., 'image/jpeg', 'image/png')
    """
    extension = Path(image_path).suffix.lower()
    media_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp"
    }
    return media_types.get(extension, "image/jpeg")


def evaluate_answer_sheet(
    question_paper_path: str,
    answer_sheet_path: str,
    answer_key_path: str = None
) -> dict:
    """
    Evaluate an answer sheet using OpenAI Vision API.
    
    Args:
        question_paper_path: Path to the question paper image
        answer_sheet_path: Path to the answer sheet image
        answer_key_path: Optional path to answer key image for reference
        
    Returns:
        Dictionary containing evaluation results
    """
    
    # Validate file paths
    if not Path(question_paper_path).exists():
        raise FileNotFoundError(f"Question paper not found: {question_paper_path}")
    if not Path(answer_sheet_path).exists():
        raise FileNotFoundError(f"Answer sheet not found: {answer_sheet_path}")
    if answer_key_path and not Path(answer_key_path).exists():
        raise FileNotFoundError(f"Answer key not found: {answer_key_path}")
    
    # Encode images to base64
    print("📋 Loading images...")
    question_paper_b64 = encode_image_to_base64(question_paper_path)
    answer_sheet_b64 = encode_image_to_base64(answer_sheet_path)
    question_media_type = get_image_media_type(question_paper_path)
    answer_media_type = get_image_media_type(answer_sheet_path)
    
    # Prepare the evaluation prompt
    evaluation_prompt = """You are an expert teacher evaluating a student's answer sheet.

Your task:
1. First, analyze the QUESTION PAPER image to understand all questions
2. Then, analyze the ANSWER SHEET image to see the student's responses
3. Compare each answer with the question requirements
4. Provide detailed evaluation

Please provide:
1. Total number of questions identified
2. For each question:
   - Question number and type (MCQ, Short Answer, Long Answer, etc.)
   - Student's answer
   - Correctness assessment
   - Marks awarded (if applicable)
   - Feedback and explanations
3. Summary statistics:
   - Total marks obtained
   - Total marks available
   - Percentage score
   - Overall performance assessment
4. Strengths and areas for improvement

Format the response in a clear, structured manner."""
    
    # Build the message content
    content = [
        {
            "type": "text",
            "text": evaluation_prompt
        },
        {
            "type": "text",
            "text": "QUESTION PAPER:"
        },
        {
            "type": "image_url",
            "image_url": {
                "url": f"data:{question_media_type};base64,{question_paper_b64}"
            }
        },
        {
            "type": "text",
            "text": "ANSWER SHEET:"
        },
        {
            "type": "image_url",
            "image_url": {
                "url": f"data:{answer_media_type};base64,{answer_sheet_b64}"
            }
        }
    ]
    
    # Add answer key if provided
    if answer_key_path:
        answer_key_b64 = encode_image_to_base64(answer_key_path)
        answer_key_media_type = get_image_media_type(answer_key_path)
        content.append({
            "type": "text",
            "text": "REFERENCE ANSWER KEY:"
        })
        content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:{answer_key_media_type};base64,{answer_key_b64}"
            }
        })
    
    # Call OpenAI Vision API
    print("🤖 Processing with OpenAI GPT-4o Vision API...")
    response = client.chat.completions.create(
        model="gpt-4o",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": content
            }
        ]
    )
    
    # Extract the evaluation result
    evaluation_result = response.choices[0].message.content
    
    return {
        "status": "success",
        "evaluation": evaluation_result,
        "question_paper": question_paper_path,
        "answer_sheet": answer_sheet_path,
        "answer_key": answer_key_path,
        "model_used": response.model,
        "usage": {
            "input_tokens": response.usage.prompt_tokens,
            "output_tokens": response.usage.completion_tokens
        }
    }


def save_evaluation_result(result: dict, output_file: str = "evaluation_result.txt"):
    """
    Save the evaluation result to a file.
    
    Args:
        result: Dictionary containing evaluation results
        output_file: Path to save the result
    """
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("ANSWER SHEET EVALUATION REPORT\n")
        f.write("=" * 80 + "\n\n")
        
        f.write(f"Question Paper: {result['question_paper']}\n")
        f.write(f"Answer Sheet: {result['answer_sheet']}\n")
        if result['answer_key']:
            f.write(f"Answer Key: {result['answer_key']}\n")
        f.write(f"Model Used: {result['model_used']}\n")
        f.write(f"Tokens Used: Input={result['usage']['input_tokens']}, Output={result['usage']['output_tokens']}\n")
        f.write("-" * 80 + "\n\n")
        
        f.write(result['evaluation'])
    
    print(f"✅ Evaluation saved to: {output_file}")


def main():
    """Main function to run the answer sheet evaluator."""
    
    print("\n" + "=" * 80)
    print("ANSWER SHEET EVALUATOR - GPT-4 Vision API")
    print("=" * 80 + "\n")
    
    # Example usage - modify these paths according to your actual files
    question_paper_path = input("Enter path to question paper image: ").strip().strip('"').strip("'")
    answer_sheet_path = input("Enter path to answer sheet image: ").strip().strip('"').strip("'")
    use_answer_key = input("Do you have an answer key image? (yes/no): ").strip().lower()
    answer_key_path = None
    
    if use_answer_key in ['yes', 'y']:
        answer_key_path = input("Enter path to answer key image: ").strip().strip('"').strip("'")
    
    try:
        # Validate paths exist
        if not Path(question_paper_path).exists():
            print(f"❌ Error: Question paper not found at {question_paper_path}")
            print(f"   Current directory: {Path.cwd()}")
            sys.exit(1)
        if not Path(answer_sheet_path).exists():
            print(f"❌ Error: Answer sheet not found at {answer_sheet_path}")
            sys.exit(1)
        if answer_key_path and not Path(answer_key_path).exists():
            print(f"❌ Error: Answer key not found at {answer_key_path}")
            sys.exit(1)
            
        # Evaluate the answer sheet
        result = evaluate_answer_sheet(
            question_paper_path=question_paper_path,
            answer_sheet_path=answer_sheet_path,
            answer_key_path=answer_key_path
        )
        
        # Display the evaluation
        print("\n" + "=" * 80)
        print("EVALUATION RESULT")
        print("=" * 80 + "\n")
        print(result['evaluation'])
        
        # Save the result
        save_evaluation_result(result)
        
        print("\n✅ Evaluation completed successfully!")
        
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"❌ Error: Invalid API key or configuration. {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error during evaluation: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
