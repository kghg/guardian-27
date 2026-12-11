// Pure platform-specific extraction contracts; selectors are best-effort, not a coverage guarantee.
const GuardianAdapters=(()=>{
 const reddit="shreddit-post,shreddit-comment,article,div.thing,[data-testid='post-container'],search-telemetry-tracker,faceplate-tracker[source='search']";
 const xKnown="article[data-testid='tweet'],[data-testid='UserCell'],[data-testid='trend'],[data-testid='typeaheadResult'],[data-testid='conversation']";
 const mirrors=new Set(['sotwe.com','www.sotwe.com','xcancel.com','www.xcancel.com','nitter.net','www.nitter.net','twstalker.com','www.twstalker.com']);
 const mirrorKnown='.timeline-item,.tweet-content,.tweet-body,article[data-nsfw],article[data-over18]';
 function get(host){host=String(host).toLowerCase();if(/(^|\.)reddit\.com$/.test(host))return {name:'reddit',unit:reddit,known:reddit};if(/(^|\.)(x|twitter)\.com$/.test(host))return {name:'x',unit:xKnown+',article',known:xKnown};if(mirrors.has(host))return {name:'x-mirror',unit:mirrorKnown+',article',known:mirrorKnown};return {name:'generic',unit:'',known:''};}
 return Object.freeze({get});
})();
if(typeof module!=='undefined')module.exports=GuardianAdapters;
