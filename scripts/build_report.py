"""Build the submission report with complete, unedited evidence images."""
from pathlib import Path
from xml.sax.saxutils import escape
import json, zipfile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/pdf'; OUT.mkdir(parents=True,exist_ok=True)
PDF=OUT/'Phase-3-Submission-Report.pdf'
W,H=landscape(A4); M=32
BLUE=HexColor('#245b99'); INK=HexColor('#202a35')
body=ParagraphStyle('body',fontName='Helvetica',fontSize=11,leading=16,textColor=INK,spaceAfter=9)
small=ParagraphStyle('small',parent=body,fontSize=9,leading=12)
c=canvas.Canvas(str(PDF),pagesize=(W,H)); c.setTitle('Nutritional Insights - Phase 3 Submission Report')
c.setAuthor('Mbama Chidera and Abel Fekadu')
page=0
def start(title,tag):
    global page
    page+=1; c.setFillColor(BLUE); c.setFont('Helvetica',9); c.drawString(M,H-25,tag.upper())
    c.setFillColor(INK); c.setFont('Helvetica-Bold',21); c.drawString(M,H-51,title)
    c.setStrokeColor(HexColor('#d3dce6')); c.line(M,27,W-M,27)
    c.setFont('Helvetica',8); c.drawString(M,15,'Nutritional Insights | Project Phase 3'); c.drawRightString(W-M,15,str(page))
def para(text,y,width=None,style=body):
    p=Paragraph(text,style); _,h=p.wrap(width or W-2*M,H); p.drawOn(c,M,y-h); return y-h-9
def end(): c.showPage()

start('Nutritional Insights','Project Phase 3 - Improve Cloud Dashboard')
y=H-80
y=para('Mbama Chidera and Abel Fekadu<br/>Evidence collected December 4, 2026 in Microsoft Edge.',y)
y=para('<b>Purpose.</b> Improve the Azure dashboard with durable dataset caching, recipe search and pagination, and authenticated access using email/password or GitHub.',y)
links=[('Live dashboard','https://calm-ground-081f68810.6.azurestaticapps.net'),('Backend health','https://diet-insights-phase3-8567601d.azurewebsites.net/api/health'),('GitHub repository (private)','https://github.com/mbama-chidera/nutritional-insights-phase3')]
for label,url in links: y=para(f'<b>{label}:</b> <link href="{url}" color="#245b99">{escape(url)}</link>',y,style=small)
y=para('The insights route, <b>/api/insights</b>, requires a valid session. An anonymous browser request returns HTTP 401. The health route is public. The private repository requires access for the instructor.',y)
rows=[['Rubric item','Marks','Screenshots'],['Cleaning only when content changes','10','7, 8'],['Precomputed visualization results','10','8, 13'],['Diet filter','5','3, 4'],['Keyword recipe search','10','3, 4'],['Pagination','5','4, 5'],['Email/password authentication','10','1, 10, 15'],['GitHub OAuth login','10','11'],['Encrypted database and password hashes','10','9, 10'],['Protected dashboard, name and logout','10','2, 15'],['Explanation and demonstration','20','12, 14 + team video']]
t=Table(rows,colWidths=[430,65,220]); t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('BACKGROUND',(0,0),(-1,0),HexColor('#eaf0f7')),('FONTSIZE',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,-1),.3,HexColor('#dde3ea'))])); _,th=t.wrap(W-2*M,H); t.drawOn(c,M,y-th)
end()

start('Processing and dashboard workflow','Implementation')
y=H-80
for text in [
'<b>Cloud services.</b> Resource group diet-analysis-phase3-rg contains a Python Azure Function, a Free Static Web App, the dietp38567601d storage account, a Flex Consumption plan and an Event Grid system topic. Private Blob containers hold the source and cached output. Azure Table Storage holds profiles and authentication records.',
'<b>Update path.</b> Uploading datasets/All_Diets.csv sends a BlobCreated event to the dataset_changed function. A 60-second blob lease serializes processing. The function hashes the CSV bytes with SHA-256 and checks whether that content version already has a persisted snapshot.',
'<b>New content.</b> The function validates columns, normalizes diet/cuisine text and imputes invalid nutrient values using column averages. It saves the cleaned CSV and calculates chart summaries for all diets and each individual diet. Results are stored in cache/versions/&lt;sha256&gt;.json. The current.json pointer is published after the output exists.',
'<b>Unchanged content.</b> Existing content versions reuse their saved snapshot, including after a restart or restoring an earlier CSV. Dashboard requests read the current persisted snapshot; they do not clean the raw CSV or regenerate chart calculations. Event delivery can repeat. Failed attempts may retry, so this is not a guarantee of transactional exactly-once execution under every failure.',
'<b>Interaction.</b> Diet selection chooses a precomputed chart view. Keyword search matches recipe names or cuisine in the cleaned records. The recipe table shows ten rows per page, with next/previous controls. Keyword search filters recipes; chart values remain the selected diet view, as labelled in the UI.',
'<b>Values.</b> The original dataset contains 7,806 recipes. Keto contains 1,512 recipes; keto plus "chicken" returns 225 recipes over 23 pages. Nutrients describe complete recipes; serving sizes are unavailable. These data are not medical or weight-loss recommendations.'
]: y=para(text,y)
end()

start('Authentication, verification and recording','Implementation and handoff')
y=H-80
for text in [
'<b>Email/password.</b> Registration validates the input and stores a PBKDF2-SHA256 password hash with a random salt and 600,000 iterations. The original password is not saved. A successful login creates an opaque session; only its SHA-256 digest is stored in the database. Sessions expire after two hours. Logout removes the session record, and protected requests check the session before reading the cache.',
'<b>GitHub.</b> An authorization-code flow requests basic profile access (read:user). The backend validates a one-use, short-lived state, exchanges the code using a server-only client secret, reads the GitHub profile and creates the app session. The dashboard consumes the returned token and removes it from the URL. Storage credentials and OAuth secrets stay in Function environment settings.',
'<b>Encryption.</b> Azure Storage encrypts data at rest using Microsoft-managed keys, including the Table database. The portal text "Blobs and files only" describes support for customer-managed keys, not a lack of Table encryption. Infrastructure encryption is an additional layer and is disabled here. HTTPS and TLS 1.2 are configured; anonymous Blob access is disabled.',
'<b>Checks completed.</b> Ten unit tests passed. Live tests covered registration, login, profile retrieval, session revocation, GitHub login, filtering, pagination, empty results and the signed-out screen. The two-version test uploaded different CSV bytes, waited for event processing, then made three authenticated requests per version. Each persisted cache blob remained unchanged. Restoring the original reused its original processing ID.',
'<b>Video still required.</b> Both team members must record their own explanation and demonstration. Show a second CSV upload, wait for the new version, refresh repeatedly to show cache reuse, then restore the original. Demonstrate both login methods, search and pagination. Use docs/presentation-guide.md; do not display passwords, keys or session tokens.',
'<b>Review and cleanup.</b> Screenshot 6 records the Azure resources before cleanup. They remain deployed for review and recording. No Phase 3 resources have been deleted. Delete them only after the owner reviews and requests cleanup; then capture the result in Azure.'
]: y=para(text,y,style=ParagraphStyle('tight',parent=body,fontSize=10.5,leading=14))
end()

evidence=[
(1,'Email registration','Email/password authentication','The registration screen offers name, email and password fields, plus the GitHub option. The dashboard is hidden while signed out.'),
(15,'Signed-out screen after logout','Protected dashboard','After signing out, the login form returns and the dashboard disappears. Sign-in supports email/password and GitHub.'),
(2,'Authenticated dashboard overview','Dashboard UI','The dashboard shows the signed-in GitHub name at the top right, the logout button, dataset totals and function execution time.'),
(11,'GitHub OAuth login result','Third-party authentication','An actual GitHub sign-in returned to the deployed dashboard as mbama-chidera. The OAuth flow uses the backend; the client secret is not exposed.'),
(14,'Four nutrient visualizations','Dashboard demonstration','Bar chart, recipe-distribution pie chart, nutrient heatmap and protein-versus-carbohydrate scatter plot use the saved chart results.'),
(3,'Diet filter and keyword search','Data interaction','Keto is selected and the keyword chicken returns 225 matching recipes. The UI states that keyword searches filter the recipe table.'),
(4,'Filtered recipes - first page','Search and pagination','Page 1 of 23 contains ten keto chicken recipes. The footer shows cache reuse, the content version and the saved processing metadata.'),
(5,'Filtered recipes - second page','Pagination','Page 2 of 23 displays different recipes. Previous and Next allow navigation without cleaning the CSV or recalculating chart summaries.'),
(8,'Two CSV versions and repeat requests','Performance optimization','Actual saved output from the live Azure verification script. The two content hashes have different processing IDs. Each version reports one successful cleaning/calculation result; three repeated requests left its cache blob unchanged. The original CSV was restored.'),
(7,'Persisted cleaned data and snapshots','Durable caching','The real Azure cache container contains cleaned/, versions/, current.json and processor.lock. Content versions survive Function restarts.'),
(13,'CSV update event subscription','Change-driven processing','The Event Grid subscription diet-dataset-updated is Succeeded and filters BlobCreated events to datasets/All_Diets.csv.'),
(10,'Stored demonstration profile','Password security','The Azure profiles table contains the demonstration account, its name, provider=email and password_hash beginning pbkdf2_sha256$600000$. The visible value is a hash, not the original password. No record was changed during inspection.'),
(9,'Azure Storage encryption','Database security','The storage account uses Microsoft-managed encryption keys. Azure Table data is encrypted at rest; the customer-managed-key support wording is separate from encryption being enabled.'),
(12,'Successful checks and deployment','Repository and validation','GitHub Actions shows successful Phase 3 checks and Azure dashboard deployments. The repository contains backend, frontend, tests, scripts and documentation.'),
(6,'Azure resources before cleanup','Deployment review','The dedicated resource group contains the Function App, Static Web App, storage account, plan and Event Grid system topic. Resources are preserved pending owner review and video recording.')]
for n,title,tag,caption in evidence:
    start(title,tag)
    image=ImageReader(str(ROOT/f'evidence/screen-{n}.png')); iw,ih=image.getSize()
    maxw=W-2*M; maxh=H-150; scale=min(maxw/iw,maxh/ih); dw,dh=iw*scale,ih*scale
    x=(W-dw)/2; top=H-67
    c.drawImage(image,x,top-dh,width=dw,height=dh,mask='auto')
    para(f'<b>Screenshot {n}.</b> {escape(caption)}',top-dh-10,style=small)
    end()
c.save()
print(PDF)

package=ROOT/'output/Phase-3-Submission-Package.zip'
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as z:
    for folder in ['backend','frontend','tests','scripts','docs','evidence','.github']:
        for f in (ROOT/folder).rglob('*'):
            if f.is_file() and '__pycache__' not in f.parts and f.name!='local.settings.json' and f.suffix!='.pyc':
                z.write(f,f.relative_to(ROOT))
    for name in ['README.md','.gitignore','.gitattributes','All_Diets.csv']: z.write(ROOT/name,name)
    z.write(PDF,PDF.name)
print(package)
