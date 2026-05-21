document
    .getElementById("registerForm")
    ?.addEventListener("submit", function(event){

        const password = document.querySelector(
            'input[name="password"]'
        ).value

        if(password.length < 6){

            event.preventDefault()

            alert(
                "La contraseña debe tener mínimo 6 caracteres"
            )
        }
    })