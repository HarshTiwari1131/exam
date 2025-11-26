"""
Example usage of the Answer Sheet Evaluator
This file demonstrates different ways to use the evaluator
"""

from answer_sheet_evaluator import evaluate_answer_sheet, save_evaluation_result
import json


# Example 1: Basic Evaluation with Just Question Paper and Answer Sheet
def example_basic():
    """Simple evaluation without answer key"""
    print("\n" + "="*80)
    print("EXAMPLE 1: Basic Evaluation")
    print("="*80)
    
    result = evaluate_answer_sheet(
        question_paper_path="path/to/question_paper.jpg",
        answer_sheet_path="path/to/answer_sheet.jpg"
    )
    
    print(result['evaluation'])
    save_evaluation_result(result, "basic_evaluation.txt")


# Example 2: Complete Evaluation with Answer Key
def example_with_answer_key():
    """Evaluation with reference answer key for better accuracy"""
    print("\n" + "="*80)
    print("EXAMPLE 2: Evaluation with Answer Key")
    print("="*80)
    
    result = evaluate_answer_sheet(
        question_paper_path="path/to/question_paper.jpg",
        answer_sheet_path="path/to/answer_sheet.jpg",
        answer_key_path="path/to/answer_key.jpg"
    )
    
    print(result['evaluation'])
    save_evaluation_result(result, "evaluation_with_key.txt")


# Example 3: Batch Processing Multiple Answer Sheets
def example_batch_processing():
    """Process multiple answer sheets for a class"""
    print("\n" + "="*80)
    print("EXAMPLE 3: Batch Processing")
    print("="*80)
    
    answer_sheets = [
        ("path/to/student1_answers.jpg", "Student_1"),
        ("path/to/student2_answers.jpg", "Student_2"),
        ("path/to/student3_answers.jpg", "Student_3"),
    ]
    
    question_paper = "path/to/question_paper.jpg"
    answer_key = "path/to/answer_key.jpg"
    
    results = []
    
    for sheet_path, student_name in answer_sheets:
        print(f"\nProcessing {student_name}...")
        try:
            result = evaluate_answer_sheet(
                question_paper_path=question_paper,
                answer_sheet_path=sheet_path,
                answer_key_path=answer_key
            )
            results.append({
                "student_name": student_name,
                "status": "success",
                "evaluation": result['evaluation']
            })
            
            # Save individual results
            output_file = f"evaluation_{student_name}.txt"
            save_evaluation_result(result, output_file)
            
        except Exception as e:
            results.append({
                "student_name": student_name,
                "status": "error",
                "error": str(e)
            })
            print(f"❌ Error processing {student_name}: {e}")
    
    # Save batch summary
    with open("batch_processing_summary.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print("\n✅ Batch processing complete. Check individual evaluation files.")


# Example 4: Custom Evaluation with Specific Criteria
def example_custom_evaluation():
    """
    For custom evaluation, modify the prompt in the main evaluator.
    Here's how to do it programmatically:
    """
    print("\n" + "="*80)
    print("EXAMPLE 4: Custom Evaluation (Manual Implementation)")
    print("="*80)
    
    print("""
    To customize evaluation criteria:
    
    1. Modify the 'evaluation_prompt' variable in evaluate_answer_sheet()
    2. Add specific grading rubric
    3. Specify marking scheme
    4. Add subject-specific instructions
    
    Example prompt modifications:
    - For Math: "Focus on working, methodology, and final answers"
    - For Essay: "Evaluate structure, grammar, content, and arguments"
    - For MCQ: "Mark correct answers, provide explanations for each"
    """)


if __name__ == "__main__":
    print("\n" + "="*80)
    print("ANSWER SHEET EVALUATOR - EXAMPLES")
    print("="*80)
    print("""
    Available Examples:
    1. Basic Evaluation (no answer key)
    2. Evaluation with Answer Key
    3. Batch Processing Multiple Sheets
    4. Custom Evaluation Instructions
    
    Note: Update file paths in examples before running!
    """)
    
    # Uncomment the example you want to run:
    # example_basic()
    # example_with_answer_key()
    # example_batch_processing()
    # example_custom_evaluation()
