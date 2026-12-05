document.querySelectorAll(".card").forEach(function (card) {
    card.addEventListener("dragstart", function (e) {
        e.dataTransfer.setData("id", card.dataset.id);
    });
});

document.querySelectorAll(".column").forEach(function (column) {
    column.addEventListener("dragover", function (e) {
        e.preventDefault();
    });

    column.addEventListener("drop", function (e) {
        const id = e.dataTransfer.getData("id");
        fetch("/tasks/" + id + "/stage", {
            method: "POST",
            body: new URLSearchParams({ stage: column.dataset.stage })
        }).then(function () {
            location.reload();
        });
    });
});
