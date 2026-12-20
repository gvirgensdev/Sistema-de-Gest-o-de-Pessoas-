
const dados = JSON.parse(
    document.getElementById("dadosDashboard").textContent
);




const graficoDepartamentos = document.getElementById(
    "graficoDepartamentos"
);

new Chart(graficoDepartamentos, {

    type: "bar",

    data: {

        labels: dados.departamentos,

        datasets: [{

            label: "Funcionários",

            data: dados.quantidades,

            backgroundColor: "#00A5AD",

            borderRadius: 8,

            maxBarThickness: 65

        }]

    },

    options: {

        responsive: true,

        maintainAspectRatio: false,

        plugins: {

            legend: {
                display: false
            }

        },

        scales: {

            y: {

                beginAtZero: true,

                ticks: {
                    precision: 0
                }

            }

        }

    }

});




const graficoFerias = document.getElementById(
    "graficoFerias"
);

const semFerias = dados.totalFuncionarios - dados.emFerias;

new Chart(graficoFerias, {

    type: "doughnut",

    data: {

        labels: [
            "Sem férias em andamento",
            "Em férias"
        ],

        datasets: [{

            data: [
                semFerias,
                dados.emFerias
            ],

            backgroundColor: [
                "#00A5AD",
                "#F59E0B"
            ],

            borderWidth: 0,

            hoverOffset: 6

        }]

    },

    options: {

        responsive: true,

        maintainAspectRatio: false,

        cutout: "70%",

        plugins: {

            legend: {
                position: "bottom"
            }

        }

    }

});