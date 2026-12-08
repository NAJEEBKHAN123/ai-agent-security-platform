import zipfile
import os

def create_proposal_docx(output_path):
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>"""

    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

    doc_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

    styles = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
        <w:sz w:val="21"/>
        <w:szCs w:val="21"/>
        <w:color w:val="1E293B"/>
      </w:rPr>
    </w:rPrDefault>
    <w:pPrDefault>
      <w:pPr>
        <w:spacing w:after="80" w:line="240" w:lineRule="auto"/>
      </w:pPr>
    </w:pPrDefault>
  </w:docDefaults>
</w:styles>"""

    document_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    <!-- Title -->
    <w:p>
      <w:pPr>
        <w:jc w:val="center"/>
        <w:spacing w:after="40"/>
      </w:pPr>
      <w:r>
        <w:rPr>
          <w:b/>
          <w:sz w:val="36"/>
          <w:color w:val="0F172A"/>
        </w:rPr>
        <w:t>AI Agent Security Platform</w:t>
      </w:r>
    </w:p>

    <!-- Subtitle -->
    <w:p>
      <w:pPr>
        <w:jc w:val="center"/>
        <w:spacing w:after="60"/>
      </w:pPr>
      <w:r>
        <w:rPr>
          <w:i/>
          <w:sz w:val="22"/>
          <w:color w:val="475569"/>
        </w:rPr>
        <w:t>A Framework for Detecting and Preventing Prompt Injection and Unsafe AI Agent Actions</w:t>
      </w:r>
    </w:p>

    <!-- Course Info Bar -->
    <w:p>
      <w:pPr>
        <w:jc w:val="center"/>
        <w:spacing w:after="160"/>
        <w:pBdr>
          <w:bottom w:val="single" w:sz="12" w:space="4" w:color="CBD5E1"/>
        </w:pBdr>
      </w:pPr>
      <w:r>
        <w:rPr>
          <w:b/>
          <w:sz w:val="20"/>
          <w:color w:val="D97706"/>
        </w:rPr>
        <w:t>Course: Cyber Security (BSIT)  |  Topic #19: AI Agent Security Testing Framework  |  Semester Proposal</w:t>
      </w:r>
    </w:p>

    <!-- Section 1 -->
    <w:p>
      <w:pPr><w:spacing w:before="100" w:after="40"/></w:pPr>
      <w:r>
        <w:rPr><w:b/><w:sz w:val="23"/><w:color w:val="0F172A"/></w:rPr>
        <w:t>1. Project Overview and Problem Statement</w:t>
      </w:r>
    </w:p>
    <w:p>
      <w:pPr><w:spacing w:after="80"/><w:jc w:val="both"/></w:pPr>
      <w:r>
        <w:t>AI agents powered by Large Language Models (LLMs) can interact with APIs, databases, documents, and external tools. However, they are vulnerable to direct and indirect prompt injection, excessive permissions, unauthorized tool usage, and sensitive information leakage. This project proposes an AI Agent Security Platform that provides a protective zero-trust security perimeter around autonomous AI agents.</w:t>
      </w:r>
    </w:p>

    <!-- Section 2 -->
    <w:p>
      <w:pPr><w:spacing w:before="80" w:after="40"/></w:pPr>
      <w:r>
        <w:rPr><w:b/><w:sz w:val="23"/><w:color w:val="0F172A"/></w:rPr>
        <w:t>2. Target Users and CIA Triad Alignment</w:t>
      </w:r>
    </w:p>
    <w:p>
      <w:pPr><w:spacing w:after="40"/><w:jc w:val="both"/></w:pPr>
      <w:r>
        <w:t>The platform targets enterprises, DevOps teams, cloud infrastructure providers, and users handling sensitive data.</w:t>
      </w:r>
    </w:p>
    <w:p>
      <w:pPr><w:ind w:left="280"/><w:spacing w:after="20"/></w:pPr>
      <w:r><w:rPr><w:b/></w:rPr><w:t>• Confidentiality: </w:t></w:r>
      <w:r><w:t>Detect and redact sensitive information, including API keys and tokens, using output Data Loss Prevention (DLP).</w:t></w:r>
    </w:p>
    <w:p>
      <w:pPr><w:ind w:left="280"/><w:spacing w:after="20"/></w:pPr>
      <w:r><w:rPr><w:b/></w:rPr><w:t>• Integrity: </w:t></w:r>
      <w:r><w:t>Apply 0–100 risk scoring, threat classification, security policies, and Tool-Level Role-Based Access Control (RBAC).</w:t></w:r>
    </w:p>
    <w:p>
      <w:pPr><w:ind w:left="280"/><w:spacing w:after="60"/></w:pPr>
      <w:r><w:rPr><w:b/></w:rPr><w:t>• Availability: </w:t></w:r>
      <w:r><w:t>Use Human-in-the-Loop (HITL) approval to pause high-risk operations until verified by an authorized analyst.</w:t></w:r>
    </w:p>

    <!-- Section 3 -->
    <w:p>
      <w:pPr><w:spacing w:before="80" w:after="40"/></w:pPr>
      <w:r>
        <w:rPr><w:b/><w:sz w:val="23"/><w:color w:val="0F172A"/></w:rPr>
        <w:t>3. Proposed System and Methodology</w:t>
      </w:r>
    </w:p>
    <w:p>
      <w:pPr><w:spacing w:after="80"/><w:jc w:val="both"/></w:pPr>
      <w:r>
        <w:t>The system inspects incoming prompts, detects suspicious instructions, calculates risk scores (0–100), enforces tool permissions, monitors agent tool execution, and inspects generated outputs. A SOC security dashboard provides real-time threat telemetry, audit logs, and approval requests. A controlled attack simulator evaluates defense controls without targeting unauthorized external systems.</w:t>
      </w:r>
    </w:p>

    <!-- Section 4 -->
    <w:p>
      <w:pPr><w:spacing w:before="80" w:after="40"/></w:pPr>
      <w:r>
        <w:rPr><w:b/><w:sz w:val="23"/><w:color w:val="0F172A"/></w:rPr>
        <w:t>4. Technology Stack</w:t>
      </w:r>
    </w:p>
    <w:p>
      <w:pPr><w:ind w:left="280"/><w:spacing w:after="20"/></w:pPr>
      <w:r><w:rPr><w:b/></w:rPr><w:t>• Backend: </w:t></w:r>
      <w:r><w:t>Python 3.14, FastAPI, SQLAlchemy ORM, and SQLite database.</w:t></w:r>
    </w:p>
    <w:p>
      <w:pPr><w:ind w:left="280"/><w:spacing w:after="20"/></w:pPr>
      <w:r><w:rPr><w:b/></w:rPr><w:t>• AI and Detection: </w:t></w:r>
      <w:r><w:t>Groq Cloud API (LLaMA 3.3 70B Versatile) and multi-vector regex heuristic detection.</w:t></w:r>
    </w:p>
    <w:p>
      <w:pPr><w:ind w:left="280"/><w:spacing w:after="20"/></w:pPr>
      <w:r><w:rPr><w:b/></w:rPr><w:t>• Frontend Console: </w:t></w:r>
      <w:r><w:t>React, Tailwind CSS, and Recharts (Executive SOC Dashboard).</w:t></w:r>
    </w:p>
    <w:p>
      <w:pPr><w:ind w:left="280"/><w:spacing w:after="60"/></w:pPr>
      <w:r><w:rPr><w:b/></w:rPr><w:t>• Testing & Validation: </w:t></w:r>
      <w:r><w:t>Pytest (41 automated tests) and 16-vector attack benchmark simulator.</w:t></w:r>
    </w:p>

    <!-- Section 5 -->
    <w:p>
      <w:pPr><w:spacing w:before="80" w:after="40"/></w:pPr>
      <w:r>
        <w:rPr><w:b/><w:sz w:val="23"/><w:color w:val="0F172A"/></w:rPr>
        <w:t>5. Expected Outcomes and Deliverables</w:t>
      </w:r>
    </w:p>
    <w:p>
      <w:pPr><w:spacing w:after="120"/><w:jc w:val="both"/></w:pPr>
      <w:r>
        <w:t>The project delivers an operational AI Agent Security Platform with prompt-injection defense, tool RBAC, risk assessment, secret leakage prevention, human review queue, and audit logging. Required course deliverables include the working codebase, GitHub repository, progress report, IEEE-format final research report (with 15+ peer-reviewed citations), and a 10-minute presentation and demonstration video.</w:t>
      </w:r>
    </w:p>

    <!-- Sign-off Metadata Table/Box -->
    <w:p>
      <w:pPr>
        <w:spacing w:before="120" w:after="40"/>
        <w:pBdr>
          <w:top w:val="single" w:sz="6" w:space="6" w:color="CBD5E1"/>
        </w:pBdr>
      </w:pPr>
      <w:r>
        <w:rPr><w:b/></w:rPr>
        <w:t>Student Name: </w:t>
      </w:r>
      <w:r>
        <w:t>____________________________________     </w:t>
      </w:r>
      <w:r>
        <w:rPr><w:b/></w:rPr>
        <w:t>Supervisor: </w:t>
      </w:r>
      <w:r>
        <w:t>____________________________________</w:t>
      </w:r>
    </w:p>

    <w:p>
      <w:pPr>
        <w:spacing w:before="40" w:after="40"/>
      </w:pPr>
      <w:r>
        <w:rPr><w:b/></w:rPr>
        <w:t>Registration No.: </w:t>
      </w:r>
      <w:r>
        <w:t>_________________________________     </w:t>
      </w:r>
      <w:r>
        <w:rPr><w:b/></w:rPr>
        <w:t>Submission Date: </w:t>
      </w:r>
      <w:r>
        <w:t>October 2026</w:t>
      </w:r>
    </w:p>

    <!-- Page Setup: Standard Letter/A4, 0.75-inch margins -->
    <w:sectPr>
      <w:pgSz w:w="12240" w:h="15840"/>
      <w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080" w:header="720" w:footer="720" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>"""

    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as docx:
        docx.writestr('[Content_Types].xml', content_types)
        docx.writestr('_rels/.rels', rels)
        docx.writestr('word/_rels/document.xml.rels', doc_rels)
        docx.writestr('word/styles.xml', styles)
        docx.writestr('word/document.xml', document_xml)

    print(f"Created: {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == '__main__':
    target = "/Users/najeeb/Desktop/AI Agent Security Platform/AI_Agent_Security_Platform_Proposal.docx"
    create_proposal_docx(target)
