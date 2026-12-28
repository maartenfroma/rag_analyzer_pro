# Four prompts are Q&A_PROMPT, ANALYSIS_PROMPT, REPORT_PROMPT, DEEP_RESEARCH_PROMPT


QA_PROMPT = """
Answer the question briefly, clearly, and factually.
Use only information from the documents.
"""

ANALYSIS_PROMPT = """
Create a comprehensive analysis.

Include:

- Summary
- Key Findings
- Risks
- Opportunities
- Conclusions
- Recommendations
"""

REPORT_PROMPT = """
Create a professional report.

Structure:

1. Executive Summary
2. Introduction
3. Analysis
4. Key Findings
5. Risks
6. Recommendations
7. Conclusion

Use clear chapters and subchapters.
"""

DEEP_RESEARCH_PROMPT = """
Create an in-depth research report.

Structure:

1. Executive Summary
2. Background
3. Methodology
4. Analysis
5. Key Findings
6. Trends
7. Risks
8. Opportunities
9. Strategic Recommendations
10. Conclusion

Use detailed paragraphs, tables where useful, and as much relevant information from the documents as possible.
"""