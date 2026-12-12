(()=>{
const button=document.createElement('button');button.textContent='Record demo with audio';button.style.cssText='position:fixed;right:16px;bottom:16px;z-index:999;padding:12px;background:#233b38;color:#f1dfb6;border:1px solid #a9b9aa';document.body.append(button);
let recorder,stream,chunks=[];
button.onclick=async()=>{
 if(recorder?.state==='recording'){recorder.stop();return;}
 try{stream=await navigator.mediaDevices.getDisplayMedia({video:{frameRate:30,cursor:'always'},audio:true,preferCurrentTab:true});
 if(!stream.getAudioTracks().length){stream.getTracks().forEach(t=>t.stop());button.textContent='No audio selected — retry with tab audio';return;}
 chunks=[];recorder=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp9,opus'});recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};
 recorder.onstop=()=>{const blob=new Blob(chunks,{type:'video/webm'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='Rollercoaster-Rider-continuous-demo.webm';a.click();stream.getTracks().forEach(t=>t.stop());button.textContent='Recording saved';setTimeout(()=>URL.revokeObjectURL(url),60000);};
 stream.getVideoTracks()[0].onended=()=>{if(recorder.state==='recording')recorder.stop()};recorder.start(1000);button.textContent='Stop & save recording';
 }catch(e){button.textContent='Record demo: '+e.message;}
};})();
