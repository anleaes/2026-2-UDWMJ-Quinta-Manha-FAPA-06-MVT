// pede confirmacao antes de excluir
function confirmarExclusao(event) {
    if (!confirm("Tem certeza que deseja excluir este registro?")) {
        event.preventDefault();
    }
}

// filtra as linhas da tabela enquanto digita
function normalizar(texto) {
    return texto.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
}

// filtra as linhas da tabela e os cartões enquanto digita
function filtrarTabela() {
    var campo = document.getElementById("busca");
    if (!campo) {
        return;
    }
    campo.addEventListener("input", function () {
        var texto = normalizar(campo.value.trim());
        var itens = document.querySelectorAll("tbody tr, .item-busca");
        itens.forEach(function (item) {
            var conteudo = item.dataset.busca || item.textContent;
            var achou = normalizar(conteudo).indexOf(texto) > -1;
            item.style.display = achou ? "" : "none";
        });
    });
}

// destaca no menu a pagina atual
function marcarMenu() {
    var links = document.querySelectorAll("a.menu-link");
    links.forEach(function (link) {
        var destino = link.getAttribute("href");
        if (destino && window.location.pathname.indexOf(destino) === 0) {
            link.classList.add("ativo");
        }
    });
}

document.addEventListener("DOMContentLoaded", function () {
    var excluir = document.querySelectorAll("a[href*='/excluir/']");
    excluir.forEach(function (link) {
        link.addEventListener("click", confirmarExclusao);
    });

    filtrarTabela();
    marcarMenu();
});