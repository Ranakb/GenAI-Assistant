# Feature 3: Confidence Scoring - Quick Start Guide

## 🚀 Getting Started

Feature 3 is **automatically enabled** - no configuration needed! When you query the knowledge base, you'll now see:

1. **Confidence Score** - A percentage showing how confident the AI is in its answer
2. **Evidence Snippets** - Supporting text from the documents that the answer is based on

## 👀 What You'll See

After asking a question about your uploaded documents:

```
┌─────────────────────────────────────┐
│ Assistant Message                   │
│ ─────────────────────────────────── │
│                                     │
│ The answer from the AI appears here │
│ with streaming animation...         │
│                                     │
│ ┌ Confidence: [████████░░░░] 81%   │
│ │                                  │
│ │ 📌 Supporting Evidence:          │
│ │                                  │
│ │ 📄 document.pdf              81% │
│ │ "Relevant excerpt from the    │
│ │  document appears here with   │
│ │  the exact matching text..."  │
│                                     │
└─────────────────────────────────────┘
```

## 🎨 Understanding the Colors

**Confidence Bar:**
- 🟢 **Green (70-100%)** - Very confident answer
- 🟡 **Amber (40-70%)** - Moderately confident
- 🔴 **Red (0-40%)** - Low confidence, use with caution

## 💡 How It Works

### Confidence Calculation
The system measures how similar your question is to the documents:
- **Distance 0 = Perfect match (100% confident)**
- **Distance 5 = Moderate match (50% confident)**
- **Distance 10 = Poor match (0% confident)**

### Evidence Snippets
Shows the actual text from your documents that supports the answer:
- Top 3 most relevant passages
- 200-character preview of each
- Confidence score for each snippet
- Source document name

## 📊 Using Confidence Scores

**High Confidence (70%+):**
- The answer is well-supported by your documents
- Safe to trust and use
- Answer directly addresses the question

**Medium Confidence (40-70%):**
- The answer is somewhat supported
- May need additional context
- Partially addresses the question

**Low Confidence (<40%):**
- The answer may not be well-supported
- Consider asking follow-up questions
- May need to upload more relevant documents

## 🔍 Using Evidence Snippets

The evidence snippets let you:

1. **Verify Answers** - See the exact source text
2. **Build Trust** - Know where information comes from
3. **Find More Context** - Understand the source document
4. **Validate Quality** - Check if evidence matches the answer

## ⚙️ Configuration (Optional)

To adjust confidence calculation parameters, edit `backend/app/core/rag_pipeline.py`:

```python
# Maximum distance threshold (lower = stricter)
max_distance = 10.0

# Number of evidence snippets to show
max_evidence = 3

# Snippet preview length
snippet_length = 200
```

Then restart the backend server.

## 🧪 Testing Feature 3

Run tests to verify everything works:

```bash
# Run from project root
python backend/scripts/test_confidence_scoring.py
```

Expected output:
```
✅ Test 1: Confidence Calculation (5/5 passed)
✅ Test 2: Evidence Extraction (3/3 passed)
✅ Test 3: Confidence Thresholds (6/6 passed)
✅ Test 4: RAG Structured Response (passed)
```

## 📱 Using in Your Workflow

### Example 1: Job Description Analysis
```
Upload: Job descriptions, requirements documents
Ask: "What are the key qualifications needed?"
See: Answer with 85% confidence backed by 3 relevant excerpts
```

### Example 2: Policy Review
```
Upload: Company policies, guidelines
Ask: "What's the vacation policy?"
See: Specific policy text with 92% confidence
```

### Example 3: Document Q&A
```
Upload: Technical documentation
Ask: "How do I configure this setting?"
See: Exact configuration steps with relevant evidence
```

## 🐛 Troubleshooting

### Confidence Always Low?
- You may need more relevant documents
- Try uploading documents that directly answer your questions
- Ask more specific questions

### Evidence Not Showing?
- Ensure documents are uploaded (check Knowledge Base in UI)
- Verify documents contain relevant information
- Try a different question

### Unexpected High Confidence?
- Check the evidence snippets - they show the actual matched text
- Confidence measures similarity, not accuracy
- Review evidence to assess answer quality

## 📚 More Information

For detailed technical documentation, see:
- `CONFIDENCE_SCORING_FEATURE_DOCS.md` - Full implementation guide
- `backend/app/core/rag_pipeline.py` - Source code with comments
- `backend/scripts/test_confidence_scoring.py` - Test examples

## ✅ What's Next?

Feature 4 (Source Highlighting) will add:
- **Interactive source links** - Click to expand evidence
- **Answer mapping** - See which source supports each sentence
- **Document preview** - View full document context
- **Source navigation** - Jump between evidence and document

---

**Status:** ✅ Live and Production Ready  
**Version:** Feature 3 - Confidence Scoring & Evidence  
**Last Updated:** January 9, 2026
