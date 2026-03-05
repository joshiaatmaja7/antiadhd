async function send(){

let input=document.getElementById("msg");
let text=input.value;

addMsg("user",text);

input.value="";

let r=await fetch("/ask",{
method:"POST",
headers:{"Content-Type":"application/json"},
body:JSON.stringify({msg:text})
});

let data=await r.json();

typeMsg(data.reply);

}

function addMsg(role,text){

let div=document.createElement("div");
div.className=role;

let bubble=document.createElement("div");
bubble.className="bubble";
bubble.innerText=text;

div.appendChild(bubble);

document.getElementById("messages").appendChild(div);

}

function typeMsg(text){

let div=document.createElement("div");
div.className="bot";

let bubble=document.createElement("div");
bubble.className="bubble";

div.appendChild(bubble);
document.getElementById("messages").appendChild(div);

let i=0;

let interval=setInterval(()=>{

bubble.innerText=text.slice(0,i);

i++;

if(i>text.length) clearInterval(interval);

},15);

}

function startVoice(){

let rec=new webkitSpeechRecognition();

rec.onresult=e=>{
document.getElementById("msg").value=e.results[0][0].transcript;
};

rec.start();

}

/* DARK MODE */

function toggleDark(){

document.body.classList.toggle("dark");

}

/* FOCUS TIMER */

let time=1500;
let timer=null;

function update(){
let m=Math.floor(time/60);
let s=time%60;

document.getElementById("focusTimer").innerText=
String(m).padStart(2,"0")+":"+String(s).padStart(2,"0");
}

function startFocus(){

if(timer) return;

document.getElementById("focusStatus").innerText="Deep Focus";

timer=setInterval(()=>{

time--;
update();

if(time<=0){

clearInterval(timer);
timer=null;

alert("Focus session finished");

}

},1000);

}

function pauseFocus(){

clearInterval(timer);
timer=null;

}

function resetFocus(){

clearInterval(timer);
timer=null;

time=1500;

update();

}

/* VOICE COMMANDS */

let cmd=new webkitSpeechRecognition();

cmd.continuous=true;

cmd.onresult=e=>{

let t=e.results[e.results.length-1][0].transcript.toLowerCase();

if(t.includes("start focus")) startFocus();
if(t.includes("pause focus")) pauseFocus();
if(t.includes("stop focus")) resetFocus();

};

cmd.start();

update();