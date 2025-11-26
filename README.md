# Answer Sheet Evaluator - Setup & Usage Guide

## Overview
This Python script uses OpenAI's GPT-4 Vision API to automatically evaluate student answer sheets by:
- Analyzing the question paper to understand all questions
- Examining the student's answer sheet
- Comparing answers with questions
- Providing detailed evaluation with marks and feedback

## Prerequisites
- Python 3.8+
- OpenAI API key with Vision API access
- Images of:
  - Question paper (JPG, PNG, GIF, or WebP)
  - Student's answer sheet (same formats)
  - Optional: Answer key (reference)

## Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up OpenAI API Key
Create a `.env` file in the project directory:
```
OPENAI_API_KEY=your_openai_api_key_here
```

Or set it as an environment variable:
```bash
# Windows PowerShell
$env:OPENAI_API_KEY="your_openai_api_key_here"

# Windows CMD
set OPENAI_API_KEY=your_openai_api_key_here
```

## Usage

### Method 1: Interactive Mode
```bash
python answer_sheet_evaluator.py
```

Follow the prompts to enter:
1. Path to question paper image
2. Path to answer sheet image
3. Optional path to answer key image

### Method 2: Using in Your Code
```python
from answer_sheet_evaluator import evaluate_answer_sheet, save_evaluation_result

# Evaluate the answer sheet
result = evaluate_answer_sheet(
    question_paper_path="path/to/question_paper.jpg",
    answer_sheet_path="path/to/answer_sheet.jpg",
    answer_key_path="path/to/answer_key.jpg"  # Optional
)

# Display evaluation
print(result['evaluation'])

# Save to file
save_evaluation_result(result, output_file="my_evaluation.txt")
```

## Output
The script generates:
1. **Console Output**: Immediate evaluation results
2. **evaluation_result.txt**: Detailed report including:
   - Question-by-question analysis
   - Marks awarded
   - Overall score and percentage
   - Strengths and improvement areas
   - Token usage statistics

## Features

✅ **Multi-Image Support**: Process question paper, answer sheet, and reference answer key
✅ **Automatic Detection**: Identifies questions, answers, and evaluation criteria
✅ **Detailed Feedback**: Provides comprehensive evaluation for each question
✅ **Score Calculation**: Calculates total marks and percentage
✅ **File Export**: Saves detailed report to text file
✅ **Error Handling**: Validates file paths and API connectivity
✅ **Multiple Formats**: Supports JPG, PNG, GIF, and WebP images

## Supported Image Formats
- JPEG (.jpg, .jpeg)
- PNG (.png)
- GIF (.gif)
- WebP (.webp)

## API Costs
Each evaluation uses OpenAI's GPT-4 Vision model. Costs depend on:
- Number of images processed
- Size of images
- Length of evaluation output

Check OpenAI pricing: https://openai.com/pricing/

## Troubleshooting

### "API key not found"
- Ensure `.env` file is in the same directory as the script
- Or set `OPENAI_API_KEY` environment variable
- Restart your terminal after setting environment variables

### "FileNotFoundError"
- Check that image file paths are correct
- Use absolute paths for reliability

### "Rate limit exceeded"
- Wait a few seconds and try again
- Check your API plan limits

### Poor Evaluation Quality
- Ensure images are clear and legible
- Images should have good contrast and lighting
- Include reference answer key for better accuracy

## Example Workflow

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set API key
$env:OPENAI_API_KEY="sk-xxxx..."

# 3. Run the evaluator
python answer_sheet_evaluator.py

# Enter paths when prompted:
# Question paper: C:\exams\physics_paper.jpg
# Answer sheet: C:\exams\student_answers.jpg
# Answer key (optional): C:\exams\answer_key.jpg

# 4. Check results in evaluation_result.txt
```

## Advanced Customization

You can modify the evaluation prompt in the `evaluate_answer_sheet()` function to:
- Change evaluation criteria
- Specify marking scheme
- Add custom instructions for grading
- Specify subject-specific requirements

## Support & Issues
For issues with:
- OpenAI API: Visit https://platform.openai.com/docs
- Script problems: Check error messages and file paths
