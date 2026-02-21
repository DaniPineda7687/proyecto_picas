const state = {
  playerName: "",
  soloGameId: null,
  roomCode: null,
  roomPoller: null,
};

const menuView = document.getElementById("menuView");
const soloView = document.getElementById("soloView");
const roomView = document.getElementById("roomView");
const globalMessage = document.getElementById("globalMessage");

const playerNameInput = document.getElementById("playerNameInput");
const joinRoomInput = document.getElementById("joinRoomInput");

const playSoloButton = document.getElementById("playSoloButton");
const createRoomButton = document.getElementById("createRoomButton");
const joinRoomButton = document.getElementById("joinRoomButton");

const soloAttemptsInfo = document.getElementById("soloAttemptsInfo");
const soloGuessInput = document.getElementById("soloGuessInput");
const soloGuessButton = document.getElementById("soloGuessButton");
const soloStatus = document.getElementById("soloStatus");
const soloHistory = document.getElementById("soloHistory");
const soloBackButton = document.getElementById("soloBackButton");

const roomCodeLabel = document.getElementById("roomCodeLabel");
const roomPlayersLabel = document.getElementById("roomPlayersLabel");
const roomTurnLabel = document.getElementById("roomTurnLabel");
const roomStatus = document.getElementById("roomStatus");
const secretSetupBox = document.getElementById("secretSetupBox");
const secretInput = document.getElementById("secretInput");
const setSecretButton = document.getElementById("setSecretButton");
const roomGuessBox = document.getElementById("roomGuessBox");
const roomGuessInput = document.getElementById("roomGuessInput");
const roomGuessButton = document.getElementById("roomGuessButton");
const roomHistory = document.getElementById("roomHistory");
const restartRoomButton = document.getElementById("restartRoomButton");
const roomBackButton = document.getElementById("roomBackButton");

function showView(view) {
  menuView.classList.add("hidden");
  soloView.classList.add("hidden");
  roomView.classList.add("hidden");
  view.classList.remove("hidden");
}

function setGlobalMessage(message, isError = false) {
  globalMessage.textContent = message;
  globalMessage.style.color = isError ? "#8e2a18" : "#295d2f";
}

function normalizedName() {
  const value = playerNameInput.value.trim();
  if (!value) {
    throw new Error("Debes escribir tu nombre para jugar.");
  }
  state.playerName = value;
  return value;
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    method: options.method || "GET",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    body: options.body ? JSON.stringify(options.body) : undefined,
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.detail || "Error inesperado");
  }
  return payload;
}

function renderSolo(game) {
  soloAttemptsInfo.textContent = `Intentos restantes: ${game.attempts_left}`;
  soloHistory.innerHTML = "";
  for (const g of game.guesses) {
    const item = document.createElement("li");
    item.textContent = `${g.guess} -> ${g.picas} picas, ${g.fijas} fijas`;
    soloHistory.appendChild(item);
  }

  if (game.status === "finished") {
    soloGuessButton.disabled = true;
    if (game.winner_name === state.playerName) {
      soloStatus.textContent = "Ganaste adivinando el número.";
    } else {
      soloStatus.textContent = "Perdiste: agotaste tus 10 intentos.";
    }
  } else {
    soloGuessButton.disabled = false;
    soloStatus.textContent = "";
  }
}

async function startSoloGame() {
  try {
    const playerName = normalizedName();
    const params = new URLSearchParams(window.location.search);
    const testSecret = params.get("test_secret");

    const body = { player_name: playerName };
    if (testSecret) {
      body.machine_secret = testSecret;
    }

    const game = await api("/api/games/solo", { method: "POST", body });
    state.soloGameId = game.id;
    showView(soloView);
    renderSolo(game);
    setGlobalMessage("Partida solo iniciada.");
  } catch (error) {
    setGlobalMessage(error.message, true);
  }
}

async function sendSoloGuess() {
  const guess = soloGuessInput.value.trim();
  if (!guess) {
    setGlobalMessage("Ingresa un número para intentar.", true);
    return;
  }

  try {
    const game = await api(`/api/games/solo/${state.soloGameId}/guess`, {
      method: "POST",
      body: { player_name: state.playerName, guess },
    });
    renderSolo(game);
    soloGuessInput.value = "";
  } catch (error) {
    setGlobalMessage(error.message, true);
  }
}

function mySecretIsSet(game) {
  if (state.playerName === game.player1_name) {
    return game.player1_secret_set;
  }
  return game.player2_secret_set;
}

function renderRoom(game) {
  roomCodeLabel.textContent = `Sala: ${game.room_code}`;
  roomPlayersLabel.textContent = `Jugadores: ${game.player1_name}${game.player2_name ? ` vs ${game.player2_name}` : " (esperando rival)"}`;

  roomHistory.innerHTML = "";
  for (const g of game.guesses) {
    const item = document.createElement("li");
    item.textContent = `${g.player_name} intentó ${g.guess} -> ${g.picas} picas, ${g.fijas} fijas`;
    roomHistory.appendChild(item);
  }

  restartRoomButton.classList.add("hidden");
  roomGuessBox.classList.add("hidden");

  if (game.status === "waiting_for_player") {
    roomTurnLabel.textContent = "";
    roomStatus.textContent = "Esperando que se una un segundo jugador.";
    secretSetupBox.classList.add("hidden");
    return;
  }

  if (game.status === "waiting_for_secrets") {
    roomTurnLabel.textContent = "";
    secretSetupBox.classList.remove("hidden");
    if (mySecretIsSet(game)) {
      roomStatus.textContent = "Tu secreto fue guardado. Esperando al otro jugador.";
      setSecretButton.disabled = true;
    } else {
      roomStatus.textContent = "Ambos jugadores deben registrar su número secreto.";
      setSecretButton.disabled = false;
    }
    return;
  }

  if (game.status === "in_progress") {
    secretSetupBox.classList.add("hidden");
    roomGuessBox.classList.remove("hidden");
    roomTurnLabel.textContent = `Turno actual: ${game.current_turn_name}`;

    if (game.current_turn_name === state.playerName) {
      roomStatus.textContent = "Es tu turno de adivinar.";
      roomGuessButton.disabled = false;
    } else {
      roomStatus.textContent = "Espera el turno del otro jugador.";
      roomGuessButton.disabled = true;
    }
    return;
  }

  if (game.status === "finished") {
    secretSetupBox.classList.add("hidden");
    roomTurnLabel.textContent = "Partida finalizada.";
    roomStatus.textContent = `Ganador: ${game.winner_name}`;
    restartRoomButton.classList.remove("hidden");
  }
}

async function refreshRoom() {
  if (!state.roomCode) {
    return;
  }

  try {
    const game = await api(`/api/rooms/${state.roomCode}`);
    renderRoom(game);
  } catch (error) {
    setGlobalMessage(error.message, true);
  }
}

function startRoomPolling() {
  stopRoomPolling();
  state.roomPoller = setInterval(refreshRoom, 1500);
}

function stopRoomPolling() {
  if (state.roomPoller) {
    clearInterval(state.roomPoller);
    state.roomPoller = null;
  }
}

async function createRoom() {
  try {
    const playerName = normalizedName();
    const game = await api("/api/rooms", {
      method: "POST",
      body: { player_name: playerName },
    });

    state.roomCode = game.room_code;
    showView(roomView);
    renderRoom(game);
    startRoomPolling();
    setGlobalMessage(`Sala creada con código ${state.roomCode}.`);
  } catch (error) {
    setGlobalMessage(error.message, true);
  }
}

async function joinRoom() {
  const roomCode = joinRoomInput.value.trim();
  if (!roomCode) {
    setGlobalMessage("Ingresa un código de sala.", true);
    return;
  }

  try {
    const playerName = normalizedName();
    const game = await api("/api/rooms/join", {
      method: "POST",
      body: { player_name: playerName, room_code: roomCode },
    });

    state.roomCode = game.room_code;
    showView(roomView);
    renderRoom(game);
    startRoomPolling();
    setGlobalMessage(`Unido a la sala ${state.roomCode}.`);
  } catch (error) {
    setGlobalMessage(error.message, true);
  }
}

async function saveSecret() {
  const secret = secretInput.value.trim();
  if (!secret) {
    setGlobalMessage("Debes ingresar tu número secreto.", true);
    return;
  }

  try {
    const game = await api(`/api/rooms/${state.roomCode}/secret`, {
      method: "POST",
      body: { player_name: state.playerName, secret },
    });

    secretInput.value = "";
    renderRoom(game);
  } catch (error) {
    setGlobalMessage(error.message, true);
  }
}

async function sendRoomGuess() {
  const guess = roomGuessInput.value.trim();
  if (!guess) {
    setGlobalMessage("Ingresa un número para adivinar.", true);
    return;
  }

  try {
    const game = await api(`/api/rooms/${state.roomCode}/guess`, {
      method: "POST",
      body: { player_name: state.playerName, guess },
    });

    roomGuessInput.value = "";
    renderRoom(game);
  } catch (error) {
    setGlobalMessage(error.message, true);
  }
}

async function restartRoom() {
  try {
    const game = await api(`/api/rooms/${state.roomCode}/restart`, {
      method: "POST",
      body: { player_name: state.playerName },
    });
    renderRoom(game);
  } catch (error) {
    setGlobalMessage(error.message, true);
  }
}

function backToMenu() {
  stopRoomPolling();
  state.soloGameId = null;
  state.roomCode = null;
  secretInput.value = "";
  roomGuessInput.value = "";
  soloGuessInput.value = "";
  setGlobalMessage("", false);
  showView(menuView);
}

playSoloButton.addEventListener("click", startSoloGame);
createRoomButton.addEventListener("click", createRoom);
joinRoomButton.addEventListener("click", joinRoom);
soloGuessButton.addEventListener("click", sendSoloGuess);
setSecretButton.addEventListener("click", saveSecret);
roomGuessButton.addEventListener("click", sendRoomGuess);
restartRoomButton.addEventListener("click", restartRoom);
soloBackButton.addEventListener("click", backToMenu);
roomBackButton.addEventListener("click", backToMenu);

showView(menuView);
