/* No URL constructed from query; only canonical administrator-selected YouTube video. */
const GuardianSearch=(()=>{
 const providers={
  'google.com':['/search','q'],'google.co.il':['/search','q'],'google.co.uk':['/search','q'],'google.de':['/search','q'],'google.fr':['/search','q'],'google.ps':['/search','q'],'google.ca':['/search','q'],'google.com.au':['/search','q'],
  'bing.com':['/search','q'],'duckduckgo.com':['/','q'],'search.yahoo.com':['/search','p'],'search.brave.com':['/search','q'],
  'reddit.com':['/search','q'],'x.com':['/search','q'],'twitter.com':['/search','q'],'youtube.com':['/results','search_query'],'m.youtube.com':['/results','search_query']};
 const joined=values=>{let total=0;for(const v of values){total+=v.length+1;if(total>2049)return ' '.repeat(2049);}return values.join(' ');};
 function route(raw){try{const u=new URL(raw);if(!['http:','https:'].includes(u.protocol)||u.username||u.password||u.port)return null;const h=u.hostname.replace(/^www\./,'');const p=Object.prototype.hasOwnProperty.call(providers,h)?providers[h]:null;const path=u.pathname.replace(/\/$/,'')||'/';if(!p){if(!/(?:^|\/)(?:search(?:\.php|\.aspx?|\/results)?|results|find|query|suche|recherche|buscar|pesquisa|ricerca)\/?$/i.test(path)&&!(/^(?:m\.|web\.|mbasic\.)?facebook\.com$/.test(h)&&/^\/search\/(?:top|posts|people|photos|videos|groups|pages|events|places|marketplace)$/.test(path)))return null;const keys=['q','query','search','search_query','searchTerm','search_term','keyword','keywords','term','s','text','k'].filter(k=>u.searchParams.has(k));if(!keys.length)return null;const q=joined(keys.flatMap(k=>u.searchParams.getAll(k)));return {query:q,key:keys[0]};}if(path!==p[0]&&!(h==='duckduckgo.com'&&path==='/html')&&!(h==='reddit.com'&&/^\/r\/[^/]+\/search$/.test(path)))return null;const q=u.searchParams.getAll(p[1]);return q.length?{query:joined(q),key:p[1]}:null;}catch{return null;}}
 function destination(raw){try{const u=new URL(raw);if(u.protocol!=='https:'||u.username||u.password||u.port)return null;const h=u.hostname;let id=null;if(['www.youtube.com','youtube.com','m.youtube.com'].includes(h)&&u.pathname==='/watch')id=u.searchParams.get('v');else if(['www.youtube.com','youtube.com','m.youtube.com'].includes(h)&&/^\/shorts\/[\w-]{11}$/.test(u.pathname))id=u.pathname.split('/').pop();else if(h==='youtu.be'&&/^\/[\w-]{11}$/.test(u.pathname))id=u.pathname.slice(1);return /^[A-Za-z0-9_-]{11}$/.test(id||'')?'https://www.youtube.com/watch?v='+id:null;}catch{return null;}}
 // Source-controlled seed defaults; administrators can override locally in Options.
 const defaults=Object.freeze({terms:Object.freeze([]),video:""});
 return Object.freeze({route,destination,defaults});
})();
if(typeof module!=='undefined')module.exports=GuardianSearch;
