/**
 * LeadRank - Google Apps Script web app.
 * Receives results from run.py, writes 4 tabs, colours rows by score,
 * appends a run log and writes a summary Google Doc. A daily trigger
 * refreshes the colours and the summary doc.
 *
 * Setup: Extensions > Apps Script in a new Google Sheet, paste this file,
 * Deploy > New deployment > Web app (Execute as: Me, Access: Anyone with the link),
 * copy the URL into LEADRANK_SHEETS_URL, then run createDailyTrigger() once.
 */

const TABS = {
  leads: ['CustomerID', 'recency', 'frequency', 'spend', 'segment', 'score', 'buy_chance', 'action', 'llm_note'],
  segments: ['segment', 'customers', 'avg_spend', 'avg_score'],
  results: ['method', 'silhouette', 'roc_auc', 'f1', 'precision_top10'],
};
const TAB_NAMES = { leads: 'Leads', segments: 'Segments', results: 'Model results', log: 'Run log' };

function doPost(e) {
  const data = JSON.parse(e.postData.contents);
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  Object.keys(TABS).forEach(key => writeTab_(ss, TAB_NAMES[key], TABS[key], data[key] || []));
  appendLog_(ss, data.log || []);
  colourLeads_(ss);
  writeSummaryDoc_(ss);
  return ContentService.createTextOutput('ok: ' + (data.leads || []).length + ' leads');
}

function writeTab_(ss, name, cols, rows) {
  const sh = ss.getSheetByName(name) || ss.insertSheet(name);
  sh.clearContents();
  const values = [cols].concat(rows.map(r => cols.map(c => r[c] === undefined ? '' : r[c])));
  sh.getRange(1, 1, values.length, cols.length).setValues(values);
  sh.getRange(1, 1, 1, cols.length).setFontWeight('bold');
  sh.setFrozenRows(1);
}

function appendLog_(ss, entries) {
  const sh = ss.getSheetByName(TAB_NAMES.log) || ss.insertSheet(TAB_NAMES.log);
  if (sh.getLastRow() === 0) sh.appendRow(['date', 'rows', 'runtime_s', 'status']);
  entries.forEach(l => sh.appendRow([l.date, l.rows, l.runtime_s, l.status]));
}

function colourLeads_(ss) {
  const sh = ss.getSheetByName(TAB_NAMES.leads);
  if (!sh || sh.getLastRow() < 2) return;
  const n = sh.getLastRow() - 1, w = TABS.leads.length;
  const scores = sh.getRange(2, TABS.leads.indexOf('score') + 1, n, 1).getValues();
  const colours = scores.map(([s]) => {
    const c = s >= 75 ? '#d9ead3' : s >= 50 ? '#fff2cc' : '#f4cccc';   // green / yellow / red
    return new Array(w).fill(c);
  });
  sh.getRange(2, 1, n, w).setBackgrounds(colours);
}

function writeSummaryDoc_(ss) {
  const props = PropertiesService.getScriptProperties();
  let doc;
  const id = props.getProperty('SUMMARY_DOC_ID');
  if (id) { doc = DocumentApp.openById(id); doc.getBody().clear(); }
  else { doc = DocumentApp.create('LeadRank summary'); props.setProperty('SUMMARY_DOC_ID', doc.getId()); }

  const body = doc.getBody();
  body.appendParagraph('LeadRank summary - ' + new Date().toDateString())
      .setHeading(DocumentApp.ParagraphHeading.HEADING1);
  const seg = ss.getSheetByName(TAB_NAMES.segments).getDataRange().getValues();
  body.appendParagraph('Segments').setHeading(DocumentApp.ParagraphHeading.HEADING2);
  body.appendTable(seg.map(r => r.map(String)));
  const res = ss.getSheetByName(TAB_NAMES.results).getDataRange().getValues();
  body.appendParagraph('Model results').setHeading(DocumentApp.ParagraphHeading.HEADING2);
  body.appendTable(res.map(r => r.map(String)));
  doc.saveAndClose();
}

/** Daily refresh: re-colour rows and rebuild the summary doc from the current sheet. */
function dailyRefresh() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  colourLeads_(ss);
  writeSummaryDoc_(ss);
}

function createDailyTrigger() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('dailyRefresh').timeBased().everyDays(1).atHour(8).create();
}
