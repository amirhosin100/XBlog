const number = document.getElementsByClassName("delete-btn").length;
const as = document.getElementsByClassName("ask");

for (let index = 0; index < number; index++) {
    const button = document.getElementById(String('button-id-'+index));
    const a = document.getElementById("a-id-"+index);
    console.log('button-id-'+index);
    console.log(button);

    function click(){
        a.classList.toggle("ask");
        active = true;
    }

    button.addEventListener("click",click);
}

