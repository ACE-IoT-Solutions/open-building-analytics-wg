import {readFileSync,writeFileSync} from 'node:fs';
import {renderNotes} from '/tmp/oba-native-profiles-sql-portal-integration-20261216/scripts/render-notes.mjs';
const root='/tmp/oba-native-profiles-sql-portal-integration-20261216';
for(const slug of ['util-interval','util-monthly']) {
 const p=`${root}/web/src/data/generated/rule-openfdd.${slug}.json`,data=JSON.parse(readFileSync(p,'utf8'));
 const url=new URL(data.notesSourcePath,'https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/');
 data.notesHtml=renderNotes(data.notes,url.href);writeFileSync(p,JSON.stringify(data,null,2)+'\n');
}
