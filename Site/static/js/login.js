
const senha = document.getElementById("senha");
const alternarSenha = document.getElementById("alternarSenha");

if (window.lucide) {
    lucide.createIcons();
}

if (senha && alternarSenha) {

    alternarSenha.addEventListener("click", function () {

        const mostrar = senha.type === "password";

        senha.type = mostrar ? "text" : "password";

        alternarSenha.innerHTML = mostrar
            ? '<i data-lucide="eye-off"></i>'
            : '<i data-lucide="eye"></i>';

        alternarSenha.setAttribute(
            "aria-label",
            mostrar ? "Ocultar senha" : "Mostrar senha"
        );

        if (window.lucide) {
            lucide.createIcons();
        }

    });

}
