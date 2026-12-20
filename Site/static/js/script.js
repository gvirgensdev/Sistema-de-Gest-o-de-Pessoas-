// ========================================
// CONTROLE DE CARGOS E DEPARTAMENTOS
// ========================================

function controlarCampo(selecao, campo, input) {

    const select = document.getElementById(selecao);
    const div = document.getElementById(campo);
    const texto = document.getElementById(input);

    if (!select || !div || !texto) {
        return;
    }

    function atualizar() {

        if (select.value === "novo") {

            div.style.display = "block";
            texto.required = true;

        } else {

            div.style.display = "none";
            texto.required = false;
            texto.value = "";

        }

    }

    select.addEventListener("change", atualizar);

    atualizar();
}

controlarCampo("cargo", "campo_novo_cargo", "novo_cargo");

controlarCampo("departamento", "campo_novo_departamento", "novo_departamento");


// ========================================
// CÁLCULO AUTOMÁTICO DE DIAS DE FÉRIAS
// ========================================

const dataInicio = document.getElementById("data_inicio");
const dataFim = document.getElementById("data_fim");
const quantidadeDias = document.getElementById("quantidade_dias");

function calcularDiasFerias() {

    if (!dataInicio.value || !dataFim.value) {

        quantidadeDias.value = "";
        return;

    }

    const inicio = new Date(dataInicio.value);
    const fim = new Date(dataFim.value);

    const diferenca = fim - inicio;

    const dias = Math.round(
        diferenca / (1000 * 60 * 60 * 24)
    ) + 1;

    if (dias > 0) {

        quantidadeDias.value = dias + " dias";

    } else {

        quantidadeDias.value = "Período inválido";

    }

}

if (dataInicio && dataFim && quantidadeDias) {

    dataInicio.addEventListener("change", calcularDiasFerias);

    dataFim.addEventListener("change", calcularDiasFerias);

    calcularDiasFerias();

}