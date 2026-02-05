# Presentation Materials

This folder contains presentation materials for the **EuroMotion Model Factory** project.

## Files

### 📄 report.md
Comprehensive technical report covering:
- Problem context and business challenge
- System dynamics methodology
- Implementation details
- Simulation results and scenarios
- Technical achievements and bug fixes
- Limitations and future work
- Conclusions and recommendations

**Format:** Markdown (can be converted to PDF using Pandoc or similar tools)

**Length:** ~2,500 words, 8 sections + appendix

**Audience:** Technical stakeholders, academic reviewers, project documentation

### 📊 slides.md
Presentation slides (16 main slides + appendix) covering:
- The challenge and Model Factory concept
- System dynamics architecture
- GenAI integration
- Dashboard interface
- Scenario analysis (3 scenarios)
- Key insights and business value
- Technical achievements
- Recommendations and Q&A

**Format:** Markdown (can be converted to PowerPoint/PDF using Marp, Pandoc, or reveal.js)

**Length:** 16 slides + 2 appendix slides

**Audience:** Executives, business stakeholders, presentation/demo

## Converting to PDF/PowerPoint

### Option 1: Using Pandoc (Recommended)

**For Report (PDF):**
```bash
pandoc report.md -o report.pdf --pdf-engine=xelatex
```

**For Slides (PDF):**
```bash
pandoc slides.md -t beamer -o slides.pdf
```

**For Slides (PowerPoint):**
```bash
pandoc slides.md -o slides.pptx
```

### Option 2: Using Marp (For Slides)

1. Install Marp CLI:
```bash
npm install -g @marp-team/marp-cli
```

2. Convert to PDF:
```bash
marp slides.md --pdf
```

3. Convert to PowerPoint:
```bash
marp slides.md --pptx
```

### Option 3: Online Converters
- **Markdown to PDF**: https://www.markdowntopdf.com/
- **Slides**: https://marp.app/ (web editor)

## Presentation Tips

### For Technical Audience
- Focus on report.md sections 2-5 (methodology, features, results)
- Deep dive into the bug fix (section 5.1)
- Show live demo of the dashboard

### For Business Audience
- Use slides.md (executive-friendly)
- Emphasize slides 7-10 (scenario analysis)
- Focus on ROI and strategic recommendations (slides 12, 14)

### For Demo
1. Start with baseline scenario (slide 7)
2. Show crisis scenario (slide 8) - enter "storm delay" in news feed
3. Demonstrate solution (slide 9) - increase safety stock
4. Let audience try different parameters

## Quick Start

**View the dashboard:**
```bash
cd "/Users/litong/Desktop/Projects/Industrial AI"
streamlit run app.py
```

**Generate PDF report:**
```bash
cd presentation
pandoc report.md -o report.pdf --pdf-engine=xelatex
```

**Generate slide deck:**
```bash
marp slides.md --pdf
# or
pandoc slides.md -t beamer -o slides.pdf
```

## Screenshots

To add screenshots to the presentation:
1. Run the Streamlit app
2. Capture screenshots of different scenarios
3. Save to this folder
4. Reference in markdown: `![Description](screenshot.png)`

## Notes

- Both documents are written in standard Markdown
- Can be viewed directly on GitHub/GitLab
- Easy to version control and collaborate
- Flexible export to multiple formats
