import io
from pypdf import PdfReader
from fpdf import FPDF
import markdown2
import re

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extracts text from a PDF file stream.
    """
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        text = ""
        for page in reader.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"
        return text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""

def convert_markdown_to_pdf(markdown_content: str, template_id: str = "standard") -> bytes:
    """
    Converts Markdown content to PDF bytes using fpdf2.
    Applies different visual styling based on template_id.
    """
    try:
        # Template-specific styling configurations
        template_styles = {
            "standard": {
                "header_font": "Helvetica",
                "body_font": "Helvetica",
                "h1_size": 18,
                "h2_size": 14,
                "h3_size": 12,
                "body_size": 10,
                "line_height": 6,
                "margins": (20, 20, 20),
                "header_spacing": 3
            },
            "tech": {
                "header_font": "Courier",
                "body_font": "Helvetica",
                "h1_size": 16,
                "h2_size": 13,
                "h3_size": 11,
                "body_size": 9,
                "line_height": 5,
                "margins": (15, 15, 15),
                "header_spacing": 2
            },
            "creative": {
                "header_font": "Helvetica",
                "body_font": "Helvetica",
                "h1_size": 20,
                "h2_size": 15,
                "h3_size": 12,
                "body_size": 10,
                "line_height": 7,
                "margins": (25, 25, 25),
                "header_spacing": 4
            },
            "minimal": {
                "header_font": "Helvetica",
                "body_font": "Helvetica",
                "h1_size": 14,
                "h2_size": 11,
                "h3_size": 10,
                "body_size": 9,
                "line_height": 5,
                "margins": (15, 15, 15),
                "header_spacing": 1
            }
        }
        
        style = template_styles.get(template_id, template_styles["standard"])
        
        # Create PDF with template-specific margins
        pdf = FPDF(format='A4')
        pdf.set_margins(left=style["margins"][0], top=style["margins"][1], right=style["margins"][2])
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=20)
        
        # Default font
        pdf.set_font(style["body_font"], size=style["body_size"])
        
        # Parse markdown line by line
        lines = markdown_content.split('\n')
        
        for line in lines:
            # Skip empty lines but add spacing
            if not line.strip():
                pdf.ln(style["line_height"] / 2)
                continue
            
            # Handle headers with template-specific styling
            if line.startswith('# '):
                pdf.ln(style["header_spacing"])
                pdf.set_font(style["header_font"], 'B', style["h1_size"])
                # For creative template, add some visual flair
                if template_id == "creative":
                    pdf.set_text_color(0, 102, 204)  # Blue color
                pdf.multi_cell(0, 10, line[2:].strip())
                pdf.set_text_color(0, 0, 0)  # Reset to black
                pdf.ln(2)
                pdf.set_font(style["body_font"], size=style["body_size"])
                
            elif line.startswith('## '):
                pdf.ln(style["header_spacing"] - 1)
                pdf.set_font(style["header_font"], 'B', style["h2_size"])
                # For tech template, use monospace for headers
                if template_id == "tech":
                    pdf.set_text_color(51, 51, 51)  # Dark gray
                pdf.multi_cell(0, 8, line[3:].strip())
                pdf.set_text_color(0, 0, 0)
                pdf.ln(1)
                pdf.set_font(style["body_font"], size=style["body_size"])
                
            elif line.startswith('### '):
                pdf.ln(1)
                pdf.set_font(style["body_font"], 'B', style["h3_size"])
                pdf.multi_cell(0, 7, line[4:].strip())
                pdf.set_font(style["body_font"], size=style["body_size"])
                
            # Handle bullet points
            elif line.startswith('- ') or line.startswith('* '):
                content = line[2:].strip()
                indent = 25 if template_id != "minimal" else 20
                
                # Save current position
                current_y = pdf.get_y()
                pdf.set_xy(indent, current_y)
                
                # Calculate available width
                available_width = pdf.w - indent - style["margins"][2]
                if available_width > 10:  # Safety check
                    pdf.multi_cell(available_width, style["line_height"], "- " + content)
                else:
                    # Fallback: use normal positioning
                    pdf.set_x(style["margins"][0])
                    pdf.multi_cell(0, style["line_height"], "- " + content)
                
            # Handle bold text (simple **text** pattern)
            elif '**' in line:
                clean_line = line.replace('**', '')
                pdf.set_font(style["body_font"], 'B', style["body_size"])
                pdf.set_x(style["margins"][0])  # Reset X position
                pdf.multi_cell(0, style["line_height"], clean_line.strip())
                pdf.set_font(style["body_font"], size=style["body_size"])
                
            # Handle italic text (simple *text* pattern)
            elif line.startswith('*') and not line.startswith('**'):
                clean_line = line.replace('*', '')
                pdf.set_font(style["body_font"], 'I', style["body_size"])
                pdf.set_x(style["margins"][0])  # Reset X position
                pdf.multi_cell(0, style["line_height"], clean_line.strip())
                pdf.set_font(style["body_font"], size=style["body_size"])
                
            # Handle blockquotes (for creative template)
            elif line.startswith('>'):
                content = line[1:].strip()
                current_y = pdf.get_y()
                pdf.set_xy(30, current_y)
                pdf.set_font(style["body_font"], 'I', style["body_size"])
                
                available_width = pdf.w - 30 - style["margins"][2]
                if available_width > 10:
                    pdf.multi_cell(available_width, style["line_height"], content)
                else:
                    pdf.set_x(style["margins"][0])
                    pdf.multi_cell(0, style["line_height"], content)
                    
                pdf.set_font(style["body_font"], size=style["body_size"])
                
            # Regular text
            else:
                # Filter out emojis and special characters for PDF
                clean_line = line.strip()
                # Remove common emojis that cause encoding issues
                for emoji in ['📧', '📱', '🔗', '✨', '🎯', '🚀', '🎨']:
                    clean_line = clean_line.replace(emoji, '')
                if clean_line:
                    pdf.set_x(style["margins"][0])  # Reset X position
                    pdf.multi_cell(0, style["line_height"], clean_line)
        
        # Return PDF as bytes
        return bytes(pdf.output())
        
    except Exception as e:
        import traceback
        print(f"Error generating PDF with fpdf2: {e}")
        print(traceback.format_exc())
        return None


