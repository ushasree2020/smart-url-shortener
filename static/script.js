// ==========================================
// Smart URL Shortener - JavaScript
// ==========================================

// ---------- Copy Short URL ----------
function copyLink() {

    const copyInput = document.getElementById("shortLink");

    if (!copyInput) return;

    navigator.clipboard.writeText(copyInput.value)
    .then(() => {

        const copyBtn = document.querySelector(".copy-btn");

        if(copyBtn){

            copyBtn.innerHTML = "✅ Copied!";

            copyBtn.style.background = "#16a34a";

            setTimeout(() => {

                copyBtn.innerHTML = "📋 Copy Link";

                copyBtn.style.background = "";

            },2000);

        }

    });

}


// ---------- Button Loading ----------
const form = document.querySelector("form");

if(form){

form.addEventListener("submit",function(){

const btn = form.querySelector("button");

if(btn){

btn.innerHTML="⏳ Shortening...";

btn.disabled=true;

}

});

}


// ---------- Input Animation ----------
const inputs=document.querySelectorAll("input");

inputs.forEach(input=>{

input.addEventListener("focus",()=>{

input.style.transform="scale(1.02)";

});

input.addEventListener("blur",()=>{

input.style.transform="scale(1)";

});

});


// ---------- Fade-in Animation ----------
window.addEventListener("load",()=>{

document.body.style.opacity="1";

});


// ---------- Scroll Animation ----------
const cards=document.querySelectorAll(".card");

const observer=new IntersectionObserver(entries=>{

entries.forEach(entry=>{

if(entry.isIntersecting){

entry.target.style.opacity="1";

entry.target.style.transform="translateY(0)";

}

});

});

cards.forEach(card=>{

card.style.opacity="0";

card.style.transform="translateY(30px)";

card.style.transition="0.6s";

observer.observe(card);

});


// ---------- Delete Confirmation ----------
const deleteButtons=document.querySelectorAll(".delete-btn");

deleteButtons.forEach(btn=>{

btn.addEventListener("click",(e)=>{

const confirmDelete=confirm("Are you sure you want to delete this URL?");

if(!confirmDelete){

e.preventDefault();

}

});

});


// ---------- Navbar Shadow ----------
window.addEventListener("scroll",()=>{

const nav=document.querySelector("nav");

if(!nav) return;

if(window.scrollY>20){

nav.style.boxShadow="0 10px 30px rgba(0,0,0,.08)";

}else{

nav.style.boxShadow="none";

}

});