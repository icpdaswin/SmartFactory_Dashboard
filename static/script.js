let currentDevice = null;

function showMenu(event, no) {
    event.preventDefault();
    currentDevice = no;
    const menu = document.getElementById("contextMenu");
    menu.style.display = "block";
    menu.style.left = `${event.pageX}px`;
    menu.style.top = `${event.pageY}px`;
}

function menuAction(action) {
    alert(`${action.toUpperCase()} device ${currentDevice}`);
    document.getElementById("contextMenu").style.display = "none";
}

function showDetail(no) {
    fetch(`/api/device/${no}`)
        .then(r => r.json())
        .then(d => {
            alert(`Device ${no} - Signal ${d.signal_dbm}, Upload ${d.upload_speed}`);
        });
}

window.addEventListener("click", () => {
    document.getElementById("contextMenu").style.display = "none";
});

