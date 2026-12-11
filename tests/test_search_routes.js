const assert=require('node:assert/strict');const R=require('../extension/search_routes.js');
for(const [url,q] of [['https://www.google.com/search?q=neutral+sentinel','neutral sentinel'],['https://www.google.co.il/search?q=a','a'],['https://www.reddit.com/r/test/search?q=a','a'],['https://x.com/search?q=a','a'],['https://www.youtube.com/results?search_query=a','a'],['https://www.bing.com/search?q=a','a'],['https://duckduckgo.com/?q=a','a'],['https://search.yahoo.com/search?p=a','a'],['https://search.brave.com/search?q=a','a']])assert.equal(R.route(url).query,q);
for(const u of ['https://www.youtube.com/watch?v=abcdefghijk','https://example.invalid/?q=a','https://x.com/home?q=a','https://google.com:444/search?q=a'])assert.equal(R.route(u),null);
assert.equal(R.destination('https://youtu.be/abcdefghijk?si=private'),'https://www.youtube.com/watch?v=abcdefghijk');
assert.equal(R.destination('https://www.youtube.com/watch?v=abcdefghijk&query=secret'),'https://www.youtube.com/watch?v=abcdefghijk');
for(const u of ['https://youtube.com.evil.invalid/watch?v=abcdefghijk','https://www.youtube.com@evil.invalid/watch?v=abcdefghijk','http://youtube.com/watch?v=abcdefghijk','https://youtube.com/results?search_query=hello','javascript:alert(1)'])assert.equal(R.destination(u),null);
assert.equal(R.route('https://example.invalid/search?q=a').query,'a');
assert.equal(R.route('https://google.com.evil.invalid/search?q=a').query,'a'); // generic search route, not trusted Google
assert.equal(R.destination('https://youtube.com/shorts/HLHFiUS-UGM?si=private'),'https://www.youtube.com/watch?v=HLHFiUS-UGM');
console.log('PASS known and generic search routes, canonical destination validation');
