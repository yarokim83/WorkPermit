import win32com.client
from typing import List, Dict, Any

def create_html_body(data_rows: List[Dict[str, Any]]) -> str:
    """Generates the HTML body for the email matching the user's image format."""
    
    # CSS styles to match the image (approximate)
    style = """
    <style>
        table { border-collapse: collapse; width: 60%; font-family: 'Malgun Gothic', sans-serif; font-size: 10pt; }
        th, td { border: 1px solid black; padding: 5px; text-align: center; }
        th { background-color: #d9d9d9; font-weight: bold; }
        .header { text-align: left; margin-bottom: 10px; font-weight: bold; }
    </style>
    """
    
    html = f"""
    <html>
    <head>{style}</head>
    <body>
        <div class="header">기술팀 작업허가서 송부 드립니다.</div>
        <table>
            <thead>
                <tr>
                    <th>SEQ</th>
                    <th>일자</th>
                    <th>회사명</th>
                    <th>작업명</th>
                    <th>책임자성명<br>(연락처포함)</th>
                    <th>업무담당자<br>(연락처포함)</th>
                    <th>투입<br>장비</th>
                    <th>작업<br>장소</th>
                    <th>인원</th>
                    <th>세부작업내용</th>
                </tr>
            </thead>
            <tbody>
    """
    
    for idx, row in enumerate(data_rows, 1):
        html += f"""
                <tr>
                    <td>{idx}</td>
                    <td>{row.get('date', '').replace(chr(10), '<br>')}</td>
                    <td>{row.get('company', '').replace(chr(10), '<br>')}</td>
                    <td>{row.get('job_name', '').replace(chr(10), '<br>')}</td>
                    <td>{row.get('manager', '').replace(chr(10), '<br>')}</td>
                    <td>{row.get('staff', '').replace(chr(10), '<br>')}</td>
                    <td>{row.get('equipment', '').replace(chr(10), '<br>')}</td>
                    <td>{row.get('location', '').replace(chr(10), '<br>')}</td>
                    <td>{row.get('personnel', '').replace(chr(10), '<br>')}</td>
                    <td>{row.get('details', '').replace(chr(10), '<br>')}</td>
                </tr>
        """
        
    html += """
            </tbody>
        </table>
        <p>-</p>
    </body>
    </html>
    """
    return html

def create_draft_email(recipient: str, subject: str, data_rows: List[Dict[str, Any]]):
    """Creates a draft email in Outlook."""
    try:
        outlook = win32com.client.Dispatch('Outlook.Application')
        mail = outlook.CreateItem(0) # 0: MailItem
        
        if recipient:
            mail.To = recipient
            
        mail.Subject = subject
        mail.HTMLBody = create_html_body(data_rows)
        
        mail.Display() # Opens the email window
        return True, "Email draft created successfully."
    except Exception as e:
        return False, f"Failed to create email: {str(e)}"
