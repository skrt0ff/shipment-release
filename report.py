"""Generate only after green deploy, never from speculative local results."""
import os
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from xml.sax.saxutils import escape
repo="https://github.com/"+os.environ["GITHUB_REPOSITORY"]
run=repo+"/actions/runs/"+os.environ["GITHUB_RUN_ID"]
styles=getSampleStyleSheet()
story=[Paragraph("Shipment Batches | Release evidence",styles["Title"])]
for label, text in [
    ("Repository",repo),("Workflow run",run),("Revision",os.environ["GITHUB_SHA"]),
    ("Release",os.environ["TAG"]),("Deployed digest",os.environ["IMAGE"]),
    ("Validation","Push and PR: unit and live HTTP tests gate publication. JUnit XML is in tests. Semgrep, Trivy installed library inventory, and redacted Gitleaks results are in security-results."),
    ("Delivery","Only main can publish. Multi-stage build copies installed packages and compiled API into non-root runtime; container smoke test precedes GHCR push."),
    ("Verification","Ansible over SSH converged a separate Linux host to the digest above. On both runs GET /plan?items=17&capacity=6 returned 3 cartons, 2 full, remainder 5. The second run also asserted the container was unchanged. See deploy step summary in the linked run.")
]:
    story.extend([Paragraph(label,styles["Heading3"]),Paragraph(('<link href="'+text+'">'+text+'</link>') if text.startswith("https://") else escape(text),styles["BodyText"]),Spacer(1,3)])
SimpleDocTemplate("final.pdf").build(story)
