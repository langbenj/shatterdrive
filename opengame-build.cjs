// Gathers the files players need into opengame-build/ for OpenGame, which hosts only static files.
const fs=require('fs'),path=require('path'),out=path.join(__dirname,'opengame-build')
fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out)
for(let f of ['index.html','art','ground','music','video'])fs.cpSync(path.join(__dirname,f),path.join(out,f),{recursive:true})
console.log('ready')
