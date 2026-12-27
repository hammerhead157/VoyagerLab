const fs=require('fs'),assert=require('assert/strict');process.chdir(__dirname);
const old=require('../TapeV5/lock.json').rom;
// R1 already holds the last two counts minus 16. Accumulate indices 5 down to 0.
const rom=old.slice(0,16).concat([0x0205,0x3302,0x4103,0xf202,0xd216,0xe011,0x0310,0x5103,0xd01a+256,0xf003,0,0xf003]);
assert.equal(rom.length,28);
const b=Buffer.alloc(56);rom.forEach((w,i)=>b.writeUInt16LE(w,2*i));fs.writeFileSync('watch43.rom',b);
const src=fs.readFileSync('../TapeV4/channel.cjs','utf8').replace('i<160;i++','i<176;i++');
fs.writeFileSync('voltage.cjs',src.slice(src.indexOf('const normals'),src.indexOf('function decode'))+'\nmodule.exports=voltage;\n');

