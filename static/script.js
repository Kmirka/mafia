function updatePlayers() {
    const code = document.getElementById("lobby-code").textContent;
    fetch(`/poll_lobby/${code}`)
        .then(res => res.json())
        .then(players => {
            const list = document.getElementById("player-list");
            list.innerHTML = "";
            players.forEach(p => {
                const li = document.createElement("li");
                li.textContent = p.nickname;
                list.appendChild(li);
            });
            document.getElementById("start-btn").style.display = players.length >= 2 ? "block" : "none";
        });
}

setInterval(updatePlayers, 2000);
window.onload = updatePlayers;
