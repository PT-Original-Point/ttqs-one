import csv, copy, hashlib, html, io, json, re, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import zipfile
from lxml import etree

R04 = Path(r'E:\TTQS\TTQS_ONE_CODEX_RUNTIME\EXTERNAL_WORK\TTQS_ONE_HUMAN_R12_3_FULL_QUALITY_REMEDIATION_20261125\0110_R09_R12_3_DOT_SCOPED_REWORK_20261126\0110_R09_L04_FORM_ITEM_BUCKET_R01_20261127\R02_DATE_WINDOW_AND_TABLE_FONT_SUCCESSOR_20261128\STATIC_REMEDIATION_SUCCESSOR_20261129_FINAL\R04_TABLE23_HEADER_LINK_20261129')
R03 = R04.parent / 'R03_LAYOUT_AND_ANNEX_REPAIR_20261129'
R05 = R04.parent / 'R05_PILOT_AND_EVIDENCE_STRENGTH_20261129'
SOURCE_DOC = R04 / '0110__問卷調查及課後行動計畫評估表等顯示目標客戶及_可直接使用成品_R04.docx'
SOURCE_REGISTER = R03 / 'synthetic_replacement_register_0110_R02_static_successor.csv'
ALIAS_REGISTER = R03 / 'synthetic_identifier_alias_register_0110_R02.csv'
DOT_RECEIPT = R04 / 'DOT_0110_R04_NATIVE_AND_ANNEX_CLOSED_G04_HOLD_20261129.json'
PARENT_MANIFEST = R04 / 'R04_FINAL_EVIDENCE_MANIFEST.json'
PARENT_BUILD = R04 / 'INTEGRATOR_0110_R04_BUILD_RECEIPT.json'
PARENT_STATIC = R04 / 'QUALITY_GATE_V2_R04_STATIC_RECEIPT_FINAL.json'
BLUEPRINT = Path(r'E:\TTQS\TTQS_ONE_CODEX_RUNTIME\CONTROL\BLUEPRINT_CURRENT.jsonl')
GATE = Path(r'E:\TTQS\TTQS_ONE_CODEX_RUNTIME\AUTOMATION\quality_gate_v2.py')
PYTHON = Path(r'C:\Users\J\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe')

def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p): return sha(p.read_bytes())
def require(cond, msg):
    if not cond: raise RuntimeError(msg)

expected = {
    SOURCE_DOC: '1289b5e9159fcc517caa43bd024549873383e5da96e99f791da6f25e1e146b6a',
    DOT_RECEIPT: '1e262521c0c79b721acb32b935f1f45340861067353dff466401bf2364c21b0f',
    PARENT_MANIFEST: 'f0a639e4fe5677e1fd8cbd64629cb26327fe76a2eedb6495849d721eec9d408e',
    PARENT_STATIC: '9f7ca0b5378518347ac987bd73c0705c403ecb6721562517c53d0db704ece3e7',
    GATE: 'f92c2157e30d1a3ad4e106e224932e9eeb3222969971a11bc30e2b1b38632328',
}
for p, h in expected.items():
    require(p.is_file(), f'MISSING_INPUT:{p}')
    require(file_sha(p) == h, f'INPUT_SHA_MISMATCH:{p}:{file_sha(p)}')
require(not R05.exists(), f'EXISTING_R05_WORK_MUST_BE_RECOVERED:{R05}')
require(SOURCE_REGISTER.is_file() and ALIAS_REGISTER.is_file(), 'REGISTER_INPUT_MISSING')
require(file_sha(SOURCE_REGISTER) == 'ea67f00e50c45b5d972aeb5da3f41d83c409e140fe744499be0ec7a0e995e24d', 'REGISTER_SHA_MISMATCH')
require(file_sha(ALIAS_REGISTER) == '57a07201c48e224014c2f68ff43432dac0b42b3a98a82d2a0e024120a58ca626', 'ALIAS_REGISTER_SHA_MISMATCH')

parent_manifest = json.loads(PARENT_MANIFEST.read_text(encoding='utf-8-sig'))
parent_build = json.loads(PARENT_BUILD.read_text(encoding='utf-8-sig'))
dot = json.loads(DOT_RECEIPT.read_text(encoding='utf-8-sig'))
require(parent_manifest.get('candidate', {}).get('sha256') == expected[SOURCE_DOC], 'PARENT_MANIFEST_CANDIDATE_MISMATCH')
require(dot.get('docx') == expected[SOURCE_DOC], 'DOT_RECEIPT_CANDIDATE_MISMATCH')
require(dot.get('status') == 'REPAIR_SCOPE_PASS_FULL_G04_HOLD', 'DOT_RECEIPT_STATUS_MISMATCH')
blueprint_bytes = BLUEPRINT.read_bytes()
bp_row = None
bp_row_sha = None
for rawline in blueprint_bytes.decode('utf-8-sig').splitlines():
    if not rawline.strip(): continue
    obj = json.loads(rawline)
    if obj.get('deliverable_id') == '0110':
        bp_row, bp_row_sha = obj, sha(rawline.encode('utf-8'))
        break
require(bp_row is not None, '0110_BLUEPRINT_ROW_MISSING')
require(bp_row_sha == 'ac4c3928af7f97d3c082c55764c03a0020839b06f8ba98927856f9df2f352063', '0110_BLUEPRINT_ROW_CHANGED')
require(sha(blueprint_bytes) == '406d0495365d0970dcf8113a42842663b8a54372a4e204cc492b7c3f8156ef3e', 'BLUEPRINT_FILE_CHANGED')

# Exact scoped body additions. No existing body/table text or calculation is rewritten.
pilot_heading = '問卷試測、修訂與再試測'
pilot_workflow = '本節規定的是後續作業方式，並不表示本案已實際施測。問卷保管角色先凍結版本並核對題目—構念、對象資格、期間、量尺及跳答；試測主持角色依核准方案帶領理解檢查，紀錄角色以去識別方式保存題號、讀者理解、障礙及處置，第二覆核角色逐筆核對原紀錄、修訂前後文字與再測結果。實際職名、責任人、日期及授權以另行核准資料為準；未取得即 UNKNOWN。'
pilot_criteria = '最低判準：讀者能用自己的話說明題意及觀察期間／資格，依指示完成跳答與量尺，並區分 0（未觀察）、空白、無效、重複及 UNKNOWN／HOLD；每題均能回到構念與來源。完成時間僅與試測前書面設定的限值比較。題意、分母、跳答或隱私任一項不清即 HOLD，記錄版本、題號、問題、修改理由、前後文本、再測判斷及第二覆核；未解項目不計分，不以彙總平均掩蓋。'
pilot_retest = '修訂後凍結新版本，按相同判準再測；每項適用判準均通過且紀錄可追溯，才可記錄該版本的試測結果。試測結果不是正式核定、真實成效或對外施測授權；正式使用仍走現行核准程序。'
pilot_example = 'SAMPLE/SYNTHETIC 短例（非真實施測）：模擬讀者把轉述誤當本人直接觀察；主持角色依 C01 記錄題意障礙並暫記 HOLD，不產生負向分數。問卷保管角色補明須本人於指定期間直接觀察；第二位模擬讀者再述後，能區分轉述與直接觀察，並依既有 0／空白／無效規則處理。此為流程演示，沒有真實受訪者、日期、回覆或試測結果，也不證明問卷效度。'
evidence_heading = '證據強度與近鄰需求界線'
evidence_current = '目前證據強度僅為工具設計／來源映射與完整 SAMPLE/SYNTHETIC 流程示例（本文件操作描述，非協會評分級別）：它顯示題目、規則和可重算示例，不證明任何版本完成真實試測、量表信效度、真實回覆或機構成果。'
evidence_next = '升至可核實實際試測，至少須有授權凍結的問卷版本與方案、目標對象／資格及實施範圍、實際邀請／施測／回收紀錄、去識別逐題原始資料及未回覆／無效／排除對帳、同意／權限與保存依據、逐題問題—修訂—再測紀錄及非作者第二覆核。若主張實際營運改善，另須可獨立核驗、定義與期間可比的原始運作資料、基線／追蹤、來源責任及替代解釋；缺件維持 UNKNOWN／HOLD，不推算真實效益。'
evidence_neighbors = '範圍辨別：本件 0110／I18-E19 是學員與客戶／夥伴知覺問卷及課後行動追蹤；0109／I18-E17 是社群網站知識討論區使用頻率分析，不測知覺；0111／I18-E20 是特殊績效及社會面成果證據登錄，不是問卷工具。三件需求與證據不可互相替代或併入。'
evidence_boundary = '本問卷不自動授分或判定正式合格；「顯著」僅按官方來源原詞處理，不代表已作統計顯著性檢定；前後知覺差異不構成訓練因果。'
new_texts = [pilot_heading, pilot_workflow, pilot_criteria, pilot_retest, pilot_example,
             evidence_heading, evidence_current, evidence_next, evidence_neighbors, evidence_boundary]
# Two headings + eight body paragraphs = ten inserted paragraphs.
require(len(new_texts) == 10, 'INTERNAL_PARAGRAPH_COUNT')
source_doc_bytes = SOURCE_DOC.read_bytes()
with zipfile.ZipFile(SOURCE_DOC, 'r') as zin:
    infos = zin.infolist()
    require(len({i.filename for i in infos}) == len(infos), 'DUPLICATE_ZIP_ENTRY')
    document_xml = zin.read('word/document.xml')
    package_entries = {i.filename: zin.read(i.filename) for i in infos}
ns = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
root = etree.fromstring(document_xml)
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
body = root.find(W+'body')
direct_paras = body.findall(W+'p')
require(len(direct_paras) == 303, f'PARENT_DIRECT_PARAGRAPH_COUNT:{len(direct_paras)}')
target_para = None
for p in direct_paras:
    t = ''.join(p.xpath('.//w:t/text()', namespaces=ns))
    if t == '真實資料替換清單（操作步驟）':
        target_para = p
        break
require(target_para is not None, 'INSERTION_ANCHOR_MISSING')
anchor_text = ''.join(target_para.xpath('.//w:t/text()', namespaces=ns))
anchor_bytes = anchor_text.encode('utf-8')
anchor_match = next((m for m in re.finditer(rb'<w:p(?:\s[^>]*)?>.*?</w:p>', document_xml, re.S) if anchor_bytes in m.group()), None)
require(anchor_match is not None, 'ANCHOR_PARAGRAPH_MISSING')
target_start, target_end = anchor_match.span()

# Locate the exact heading and plain body paragraph templates from R04.
para_matches = list(re.finditer(rb'<w:p(?:\s[^>]*)?>.*?</w:p>', document_xml, re.S))
heading_template = next((m.group() for m in para_matches if '品質檢查、退件及暫緩規則'.encode('utf-8') in m.group()), None)
body_template = None
for m in para_matches:
    x = m.group()
    if b'<w:pStyle w:val="FirstParagraph"' not in x or b'<w:numPr>' in x or b'<w:bookmarkStart' in x or b'<w:bookmarkEnd' in x:
        continue
    if b'<w:b' in x:
        continue
    tnodes = re.findall(rb'<w:t(?:\s[^>]*)?>(.*?)</w:t>', x, re.S)
    if len(tnodes) == 1 and tnodes[0] and bytes.fromhex("e59ca8e69cace8999be6a78be4be8be4b8ad") in tnodes[0]:
        body_template = x
        break
require(heading_template is not None, 'HEADING_TEMPLATE_MISSING')
require(body_template is not None, 'BODY_TEMPLATE_MISSING')
require(len(re.findall(rb'<w:t(?:\s[^>]*)?>.*?</w:t>', heading_template, re.S)) == 1, 'HEADING_TEMPLATE_NOT_SINGLE_TEXT')
require(len(re.findall(rb'<w:t(?:\s[^>]*)?>.*?</w:t>', body_template, re.S)) == 1, 'BODY_TEMPLATE_NOT_SINGLE_TEXT')

existing_ids = set(re.findall(rb'w14:paraId="([0-9A-Fa-f]{8})"', document_xml))
def make_para(template, text, ordinal):
    escaped = html.escape(text, quote=False).encode('utf-8')
    def replace_text(m):
        return m.group(1) + escaped + m.group(2)
    result, count = re.subn(rb'(<w:t(?:\s[^>]*)?>).*?(</w:t>)', replace_text, template, count=1, flags=re.S)
    require(count == 1, f'TEXT_NODE_REPLACEMENT_FAILED:{ordinal}')
    # Remove copied bookmark and editing-session identifiers; give each new paragraph a unique paraId.
    result = re.sub(rb'<w:bookmark(?:Start|End)\b[^>]*/>', b'', result)
    result = re.sub(rb'\s+w:rsid(?:R|RDefault|P|Del|RPr)="[^"]*"', b'', result)
    result = re.sub(rb'\s+w14:(?:paraId|textId)="[^"]*"', b'', result)
    new_id = hashlib.sha256((f'0110-R05-{ordinal}:' + text).encode('utf-8')).hexdigest()[:8].upper()
    salt = 0
    while new_id.encode('ascii') in existing_ids:
        salt += 1
        new_id = hashlib.sha256((f'0110-R05-{ordinal}-{salt}:' + text).encode('utf-8')).hexdigest()[:8].upper()
    existing_ids.add(new_id.encode('ascii'))
    result, n = re.subn(rb'(<w:p\b[^>]*)(>)', lambda m: m.group(1) + f' w14:paraId="{new_id}" w14:textId="77777777"'.encode('ascii') + m.group(2), result, count=1)
    require(n == 1, f'PARA_ID_INSERT_FAILED:{ordinal}')
    return result

paragraph_bytes = []
for i, text in enumerate(new_texts):
    template = heading_template if i in (0,5) else body_template
    paragraph_bytes.append(make_para(template, text, i+1))
insert_bytes = b''.join(paragraph_bytes)
new_document_xml = document_xml[:target_start] + insert_bytes + document_xml[target_start:]
etree.fromstring(new_document_xml)
require(new_document_xml.replace(insert_bytes, b'', 1) == document_xml, 'DOCUMENT_XML_NOT_INSERT_ONLY')

# Read the authoritative 12-column register, preserve its original bytes, append one SAMPLE row.
register_bytes = SOURCE_REGISTER.read_bytes()
require(register_bytes.startswith(b'\xef\xbb\xbf') and register_bytes.endswith(b'\r\n'), 'REGISTER_ENCODING_OR_EOL_CHANGED')
with SOURCE_REGISTER.open('r', encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
require(len(rows) == 249, f'PARENT_REGISTER_ROW_COUNT:{len(rows)}')
headers = list(rows[0].keys())
required_headers = ['doc_id','scenario_id','fact_id','field','synthetic_value','effective_date','document_section','calculation_or_basis','source_status','real_replacement_action','fact_type','responsible_role']
require(headers == required_headers, 'REGISTER_SCHEMA_MISMATCH')
require(not any(r.get('fact_id') == 'SYN-0110-R05-001' for r in rows), 'NEW_FACT_ID_ALREADY_PRESENT')
# New sample paragraph is inserted immediately before the evidence heading; its direct-body index is computed after patch.
new_root = etree.fromstring(new_document_xml)
new_body = new_root.find(W+'body')
new_direct = new_body.findall(W+'p')
sample_idx = next(i for i,p in enumerate(new_direct) if ''.join(p.xpath('.//w:t/text()',namespaces=ns)) == pilot_example)
fact = {
    'doc_id':'0110',
    'scenario_id':'SAMPLE/SYNTHETIC pilot revision and retest demonstration',
    'fact_id':'SYN-0110-R05-001',
    'field':'questionnaire_quality.pilot_revision_retest.example',
    'synthetic_value':pilot_example,
    'effective_date':'N/A: no date asserted',
    'document_section':f'DOCX main-body paragraph {sample_idx} (0-based direct-body paragraph), under「{pilot_heading}」; SAMPLE/SYNTHETIC short example.',
    'calculation_or_basis':'Hypothetical process illustration only; no calculation, actual administration, respondent, response, or validity claim is asserted.',
    'source_status':'SAMPLE/SYNTHETIC',
    'real_replacement_action':'Replace only when an authorized real pilot record is available: frozen instrument version and protocol, implementation scope and eligibility, de-identified original issue/revision/retest record, and independent second review. Record roles/dates only from source; otherwise retain SAMPLE/SYNTHETIC.',
    'fact_type':'synthetic_questionnaire_pilot_revision_retest_example',
    'responsible_role':'SAMPLE functional roles in a hypothetical example only; no real person, actual operator, or approval is asserted.'
}
require(all(str(fact.get(k,'')).strip() for k in required_headers), 'NEW_FACT_INCOMPLETE')
# csv writer emits UTF-8 and CRLF; prepend the exact existing file bytes to preserve all 249 records byte-for-byte.
buf = io.StringIO(newline='')
writer = csv.DictWriter(buf, fieldnames=headers, lineterminator='\r\n', extrasaction='raise')
writer.writerow(fact)
append_bytes = buf.getvalue().encode('utf-8')
new_register_bytes = register_bytes + append_bytes
with io.TextIOWrapper(io.BytesIO(new_register_bytes), encoding='utf-8-sig', newline='') as f:
    new_rows = list(csv.DictReader(f))
require(len(new_rows) == 250, f'NEW_REGISTER_ROW_COUNT:{len(new_rows)}')
require(new_rows[:249] == rows and new_rows[249] == fact, 'REGISTER_PREFIX_OR_APPEND_MISMATCH')
require(len({r['field'] for r in new_rows}) == 250, 'REGISTER_FIELD_PATH_DUPLICATE')
require(len({r['fact_id'] for r in new_rows}) == 250, 'REGISTER_FACT_ID_DUPLICATE')

# Validate/copy the exact parent attachments and alias register; no attachment bytes are edited.
attachment_items = parent_manifest['attachments']
attachment_payloads = []
for item in attachment_items:
    src = R04 / item['path']
    require(src.is_file() and file_sha(src) == item['sha256'] and src.stat().st_size == item['bytes'], f'PARENT_ATTACHMENT_MISMATCH:{item["path"]}')
    attachment_payloads.append((item, src.read_bytes()))
alias_bytes = ALIAS_REGISTER.read_bytes()
parent_reg_manifest = next(x for x in parent_manifest['unchanged_registers'] if Path(x['path']).name == ALIAS_REGISTER.name)
require(sha(alias_bytes) == parent_reg_manifest['sha256'], 'PARENT_ALIAS_BINDING_MISMATCH')

# Create the isolated successor only after all source gates have passed.
R05.mkdir()
(R05/'qa').mkdir()
(R05/'archive_parent_bytes').mkdir()
candidate_name = '0110__問卷調查及課後行動計畫評估表等顯示目標客戶及_可直接使用成品_R05.docx'
candidate = R05/candidate_name
new_reg = R05/'synthetic_replacement_register_0110_R05_pilot_evidence.csv'
alias_out = R05/ALIAS_REGISTER.name
# Copy the package while preserving all uncompressed member payloads except word/document.xml.
with zipfile.ZipFile(SOURCE_DOC,'r') as zin, zipfile.ZipFile(candidate,'w',compression=zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        payload = new_document_xml if info.filename == 'word/document.xml' else zin.read(info.filename)
        zout.writestr(copy.copy(info), payload)
new_doc_bytes = candidate.read_bytes()
with zipfile.ZipFile(candidate,'r') as znew:
    bad = znew.testzip()
    require(bad is None, f'DOCX_ZIP_TEST_FAILED:{bad}')
    after_entries = {n:znew.read(n) for n in znew.namelist()}
require(set(after_entries) == set(package_entries), 'ZIP_ENTRY_SET_CHANGED')
changed_entries = [n for n in package_entries if sha(package_entries[n]) != sha(after_entries[n])]
require(changed_entries == ['word/document.xml'], f'UNEXPECTED_PACKAGE_PARTS_CHANGED:{changed_entries}')
require(after_entries['word/document.xml'] == new_document_xml, 'DOC_XML_BYTES_MISMATCH')
new_table_count = len(etree.fromstring(new_document_xml).xpath('.//w:body/w:tbl',namespaces=ns))
require(new_table_count == 37, f'TABLE_COUNT_CHANGED:{new_table_count}')
with new_reg.open('wb') as f: f.write(new_register_bytes)
alias_out.write_bytes(alias_bytes)
for item, payload in attachment_payloads:
    out=R05/item['path']
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_bytes(payload)
(R05/'PARENT_R04_FINAL_EVIDENCE_MANIFEST.json').write_bytes(PARENT_MANIFEST.read_bytes())
(R05/'PARENT_DOT_R04_SCOPE_RECEIPT.json').write_bytes(DOT_RECEIPT.read_bytes())

new_doc_sha = sha(new_doc_bytes)
new_reg_sha = sha(new_register_bytes)
alias_sha = sha(alias_bytes)
gate_sha = file_sha(GATE)
bp_file_sha = sha(blueprint_bytes)
# Compare old table payloads via XML canonical form; raw insertion left every table node untouched.
old_root=etree.fromstring(document_xml)
old_tables=old_root.xpath('.//w:body/w:tbl',namespaces=ns)
new_tables=etree.fromstring(new_document_xml).xpath('.//w:body/w:tbl',namespaces=ns)
require(len(old_tables)==len(new_tables)==37, 'TABLE_COUNT_DELTA')
table_deltas=[]
for i,(a,b) in enumerate(zip(old_tables,new_tables),1):
    ca=etree.tostring(a,method='c14n')
    cb=etree.tostring(b,method='c14n')
    if ca != cb: table_deltas.append(i)
require(not table_deltas, f'TABLE_CONTENT_CHANGED:{table_deltas}')
# Confirm paragraph additions and old body direct paragraph order.
old_direct_text=[''.join(p.xpath('.//w:t/text()',namespaces=ns)) for p in old_root.find(W+'body').findall(W+'p')]
new_direct_text=[''.join(p.xpath('.//w:t/text()',namespaces=ns)) for p in etree.fromstring(new_document_xml).find(W+'body').findall(W+'p')]
cursor=0
for text in new_direct_text:
    if cursor < len(old_direct_text) and text == old_direct_text[cursor]:
        cursor += 1
require(cursor==len(old_direct_text), f'OLD_DIRECT_PARAGRAPH_SEQUENCE_LOST:{cursor}/{len(old_direct_text)}')
require(len(new_direct_text)==len(old_direct_text)+10, 'DIRECT_PARAGRAPH_DELTA_MISMATCH')

# Fresh truth-bound build receipt from all actual SAMPLE rows.
with new_reg.open('r',encoding='utf-8-sig',newline='') as f: all_rows=list(csv.DictReader(f))
fact_keys=['fact_id','scenario_id','field','fact_type','synthetic_value','effective_date','document_section','calculation_or_basis','source_status','real_replacement_action','responsible_role']
synthetic_facts=[{k:r[k] for k in fact_keys} for r in all_rows if r.get('source_status')=='SAMPLE/SYNTHETIC']
nonsynthetic=[{'fact_id':r.get('fact_id',''),'field':r.get('field',''),'source_status':r.get('source_status','')} for r in all_rows if r.get('source_status')!='SAMPLE/SYNTHETIC']
require(len(synthetic_facts)==249, f'SYNTHETIC_FACT_COUNT:{len(synthetic_facts)}')
now_local=datetime.now().astimezone().isoformat()
now_utc=datetime.now(timezone.utc).isoformat()
def source_record(path, digest, role):
    return {'path':str(path),'sha256':digest,'role':role}
sources=[
    source_record(SOURCE_DOC,expected[SOURCE_DOC],'Exact parent candidate; no source text, table, formula, or attachment overwritten.'),
    source_record(DOT_RECEIPT,expected[DOT_RECEIPT],'Exact scoped disposition; only its two remaining ranges are addressed.'),
    source_record(PARENT_MANIFEST,expected[PARENT_MANIFEST],'Exact parent package, attachment, static, and native visual bindings.'),
    source_record(BLUEPRINT,bp_file_sha,'Current blueprint source read; 0110 row hash '+bp_row_sha+'.'),
    source_record(SOURCE_REGISTER,file_sha(SOURCE_REGISTER),'Exact 249-row parent register; preserved as byte prefix.'),
    source_record(PARENT_BUILD,file_sha(PARENT_BUILD),'Parent build and source chain reference.'),
    source_record(PARENT_STATIC,expected[PARENT_STATIC],'Parent static PASS for R04 only; not reused for R05.')
]
parent_r04 = {'path':str(SOURCE_DOC),'sha256':expected[SOURCE_DOC],'bytes':len(source_doc_bytes)}
register_obj={
    'path':str(new_reg),'sha256':new_reg_sha,'rows':len(all_rows),
    'unique_field_paths':len({r['field'] for r in all_rows}),
    'source_r02_json_sha256':parent_build.get('register_projection',{}).get('source_r02_json_sha256'),
    'content_changed':True,'parent_sha256':file_sha(SOURCE_REGISTER),
    'parent_rows_preserved_bytewise':249,'appended_rows':1
}
alias_obj={'path':str(alias_out),'sha256':alias_sha,'rows':3,'business_fact_count_delta':0,'content_changed':False}
package_bindings=[]
for item,_ in attachment_payloads:
    package_bindings.append({'path':str(R05/item['path']),'sha256':item['sha256'],'bytes':item['bytes'],'role':item['role'],'unchanged_from_R04':True})
build_receipt={
    'project_id':'TTQS_ONE','deliverable_id':'0110','requirement_id':'I18-E19',
    'isolated_revision':'R05','status':'ISOLATED_CANDIDATE_PENDING_REVIEW',
    'builder':{'role':'Codex sole local integrator','method':'Byte-preserving insertion of ten OOXML paragraphs before the existing replacement-checklist heading in word/document.xml; append one exact SAMPLE/SYNTHETIC fact row; no table, formula, date, attachment, or existing paragraph content rewritten.'},
    'observed_local':now_local,'observed_utc':now_utc,
    'host':'Windows local executor; host name not asserted in this receipt.',
    'candidate_path':str(candidate),'candidate_sha256':new_doc_sha,'candidate_bytes':len(new_doc_bytes),
    'input_candidate_path':str(SOURCE_DOC),'input_candidate_sha256':expected[SOURCE_DOC],
    'sources_read':sources,
    'source_packet_inherited_reference':parent_build.get('source_packet_inherited_reference'),
    'unique_blueprint_source_sha256':parent_build.get('unique_blueprint_source_sha256'),
    'current_blueprint_row_sha256':bp_row_sha,
    'version_basis':parent_build.get('version_basis'),
    'synthetic_facts':synthetic_facts,
    'non_synthetic_register_items':nonsynthetic,
    'register_projection':register_obj,'alias_register':alias_obj,
    'build_scope':{
        'paragraph_patches':10,'inserted_paragraphs':10,'changed_ooxml_parts':['word/document.xml'],
        'zip_entry_payloads_changed':changed_entries,'table_count':37,'table_payload_delta_count':0,
        'existing_direct_body_paragraphs_preserved_in_order':len(old_direct_text),
        'preserved_dates_annex_and_calculations':True,
        'attachment_bytes_reused_exact':True,'word_rendered':False,
        'scoped_requirements':['questionnaire pilot/revision/retest roles and minimum criteria','current evidence strength and evidence needed for next level','scope distinction from 0109/I18-E17 and 0111/I18-E20','no auto-rating, no statistical significance claim, no causal claim']
    },
    'quality_scope':{
        'static_gate':'PENDING_AT_BUILD_TIME',
        'visual_and_word_native':'NOT_RUN; R04 29-page evidence is parent-only and not bound to R05',
        'independent_semantic':'PENDING_DOT',
        'formal_acceptance':'NOT_GRANTED','real_status':'UNKNOWN/HOLD'
    },
    'no_shared_write':True,'no_github_write':True,
    'package_binding':{'path':'R05_PRECHECK_MANIFEST.json','sha256':'PENDING'},
    'layout_delta':{'status':'NOT_RUN_BY_SCOPED_REQUEST','parent_R04_pages':29,'parent_R04_pdf_sha256':parent_manifest['native_word_visual']['native_pdf_sha256'],'new_SHA_visual_inheritance':'NONE'},
    'word_native':{'status':'NOT_RUN','pages':None,'pdf_sha256':None}
}
build_path=R05/'R05_SCOPED_BUILD_RECEIPT.json'
build_bytes=(json.dumps(build_receipt,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
build_path.write_bytes(build_bytes)
# Run the existing official deterministic gate on this exact candidate, full current scope, register, blueprint, and truthful build receipt.
static_path=R05/'qa'/'QUALITY_GATE_V2_R05_STATIC_RECEIPT.json'
cmd=[str(PYTHON),str(GATE),'--register',str(new_reg),'--build-receipt',str(build_path),'--blueprint-jsonl',str(BLUEPRINT),'--json-out',str(static_path),str(candidate)]
proc=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=180)
stdout=proc.stdout[-12000:]
stderr=proc.stderr[-12000:]
require(static_path.exists(),f'STATIC_RECEIPT_NOT_WRITTEN:exit={proc.returncode}:stdout={stdout}:stderr={stderr}')
static_bytes=static_path.read_bytes()
static_result=json.loads(static_bytes.decode('utf-8-sig'))
static_items=static_result if isinstance(static_result,list) else [static_result]
this_result=next((x for x in static_items if x.get('file')==str(candidate)), static_items[0] if static_items else {})
static_status=this_result.get('status','UNKNOWN')
static_fail=this_result.get('hard_fail',[])
static_warn=this_result.get('warnings',[])
# Update only a separate final precheck manifest; build receipt remains immutable input to the static run.
manifest={
    'schema':'TTQS_ONE_R12_3_ISOLATED_CANDIDATE_PRECHECK_V1',
    'project_id':'TTQS_ONE','doc_id':'0110','requirement_id':'I18-E19','revision':'R05',
    'status':'ISOLATED_CANDIDATE_PENDING_DOT_REVIEW',
    'parent':parent_r04,
    'candidate':{'path':str(candidate),'sha256':new_doc_sha,'bytes':len(new_doc_bytes)},
    'scoped_delta':{
        'inserted_headings':[pilot_heading,evidence_heading],
        'inserted_body_paragraphs':8,
        'inserted_total_paragraphs':10,
        'anchor':'immediately before existing heading 真實資料替換清單（操作步驟）',
        'changed_ooxml_parts':['word/document.xml'],
        'existing_direct_body_paragraphs_preserved_in_order':len(old_direct_text),
        'tables':{'count':37,'changed':0},
        'calculations':'No existing formula or numeric result changed.',
        'attachments':'No attachment content changed; all four parent attachment byte sequences included unchanged.',
        'layout':'Not reopened; R04 29-page evidence remains bound only to the R04 SHA.'
    },
    'synthetic_register':{'path':str(new_reg),'sha256':new_reg_sha,'parent_sha256':file_sha(SOURCE_REGISTER),'parent_rows_bytewise_preserved':249,'row_count':250,'appended_fact_ids':['SYN-0110-R05-001'],'source_status':'SAMPLE/SYNTHETIC'},
    'alias_register':{'path':str(alias_out),'sha256':alias_sha,'rows':3,'changed':False},
    'attachments':package_bindings,
    'parent_evidence':{
        'dot_receipt':{'path':str(DOT_RECEIPT),'sha256':expected[DOT_RECEIPT]},
        'parent_manifest':{'path':str(PARENT_MANIFEST),'sha256':expected[PARENT_MANIFEST]},
        'parent_static':{'path':str(PARENT_STATIC),'sha256':expected[PARENT_STATIC],'status':'PASS_STATIC for R04 only'},
        'parent_native_visual':parent_manifest['native_word_visual']
    },
    'static_gate':{'path':str(static_path),'sha256':sha(static_bytes),'status':static_status,'hard_fail':static_fail,'warnings':static_warn,'gate_script_sha256':gate_sha,'exit_code':proc.returncode},
    'build_receipt':{'path':str(build_path),'sha256':sha(build_bytes)},
    'native_word_visual':{'status':'NOT_RUN_FOR_R05','pdf_sha256':None,'pages':None,'parent_R04_visual_not_inherited':True},
    'independent_semantic':'PENDING_DOT',
    'formal_acceptance':'NOT_GRANTED','real_status':'UNKNOWN/HOLD',
    'no_shared_write':True,'no_github_write':True
}
manifest_path=R05/'R05_PRECHECK_MANIFEST.json'
manifest_bytes=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
manifest_path.write_bytes(manifest_bytes)
# Update the build receipt package-binding pointer is deliberately not done: the receipt was consumed by static gate and is immutable.
print(json.dumps({
    'status':'CREATED',
    'R05_DIR':str(R05),
    'CANDIDATE':str(candidate),
    'CANDIDATE_SHA256':new_doc_sha,
    'CANDIDATE_BYTES':len(new_doc_bytes),
    'REGISTER':str(new_reg),
    'REGISTER_SHA256':new_reg_sha,
    'REGISTER_ROWS':len(all_rows),
    'REGISTER_PREFIX_ROWS_PRESERVED':249,
    'APPENDED_FACT_ID':'SYN-0110-R05-001',
    'SAMPLE_BODY_PARAGRAPH_INDEX':sample_idx,
    'INSERTED_PARAGRAPHS':len(new_texts),
    'CHANGED_ZIP_ENTRY_PAYLOADS':changed_entries,
    'TABLES':new_table_count,
    'TABLE_DIFF_COUNT':len(table_deltas),
    'ATTACHMENTS_COPIED':len(package_bindings),
    'STATIC_EXIT':proc.returncode,
    'STATIC_STATUS':static_status,
    'STATIC_HARD_FAIL':static_fail,
    'STATIC_WARNINGS':static_warn,
    'STATIC_RECEIPT_SHA256':sha(static_bytes),
    'BUILD_RECEIPT_SHA256':sha(build_bytes),
    'PRECHECK_MANIFEST_SHA256':sha(manifest_bytes),
    'STDOUT_TAIL':stdout[-2000:],
    'STDERR_TAIL':stderr[-2000:]
},ensure_ascii=True))