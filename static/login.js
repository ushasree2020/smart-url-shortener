// ==========================================
// SMART URL SHORTENER LOGIN PAGE
// login.js
// ==========================================


// ===============================
// Show / Hide Password
// ===============================

function togglePassword(){

    const password=document.getElementById("password");

    const eye=document.getElementById("eye");

    if(password.type==="password"){

        password.type="text";

        eye.classList.remove("fa-eye");

        eye.classList.add("fa-eye-slash");

    }

    else{

        password.type="password";

        eye.classList.remove("fa-eye-slash");

        eye.classList.add("fa-eye");

    }

}


// ===============================
// Input Animation
// ===============================

const inputs=document.querySelectorAll("input");

inputs.forEach(input=>{

input.addEventListener("focus",()=>{

input.parentElement.style.transform="scale(1.02)";

});

input.addEventListener("blur",()=>{

input.parentElement.style.transform="scale(1)";

});

});


// ===============================
// Button Loading
// ===============================

const form=document.querySelector("form");

if(form){

form.addEventListener("submit",()=>{

const btn=document.querySelector(".login-btn");

btn.innerHTML="<i class='fa-solid fa-spinner fa-spin'></i> Signing In...";

btn.disabled=true;

});

}


// ===============================
// Fade Animation
// ===============================

window.onload=()=>{

document.querySelector(".login-container").style.opacity="1";

};