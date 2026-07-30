console.log("SmartLab NFC Login JS Loaded");


document.addEventListener(
"DOMContentLoaded",
()=>{


const form =
document.querySelector("form");


const nfcButton =
document.getElementById(
"nfcLoginBtn"
);


const nfcModal =
document.getElementById(
"nfcModal"
);


const cancelButton =
document.getElementById(
"cancelNfcBtn"
);



let polling = null;



// =====================
// PASSWORD LOGIN
// =====================


if(form){


form.addEventListener(
"submit",
(e)=>{


let username =
document.querySelector(
"input[name='username']"
);


let password =
document.querySelector(
"input[name='password']"
);



username.value =
username.value.trim();


password.value =
password.value.trim();



if(username.value===""){


alert(
"Username required"
);


e.preventDefault();

return;


}



if(password.value===""){


alert(
"Password required"
);


e.preventDefault();

return;


}



});


}





// =====================
// NFC BUTTON
// =====================


nfcButton.addEventListener(
"click",
()=>{


console.log(
"NFC Button Clicked"
);



nfcModal.style.display =
"flex";



polling =
setInterval(
checkNFC,
1000
);



});





// =====================
// CANCEL
// =====================


cancelButton.addEventListener(
"click",
()=>{


clearInterval(
polling
);


nfcModal.style.display =
"none";


});





// =====================
// CHECK NFC
// =====================


async function checkNFC(){


try{


let response =
await fetch(
"/nfc_status"
);


let data =
await response.json();



console.log(data);



if(
data.status === "card_detected"
){


clearInterval(
polling
);


nfcLogin(
data.uid
);


}



}

catch(error){


console.log(
error
);


}


}





// =====================
// NFC LOGIN
// =====================


async function nfcLogin(uid){


let response =
await fetch(
"/nfc_login",
{


method:"POST",


headers:{


"Content-Type":
"application/json"


},


body:JSON.stringify({

uid:uid

})


});


let data =
await response.json();



if(
data.status==="success"
){


alert(
"Teacher Logged In Successfully"
);



window.location =
data.redirect;


}

else{


alert(
data.message
);


}


}



});