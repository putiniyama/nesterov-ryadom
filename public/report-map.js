// The map and its tiles are requested only after the resident opens the picker.
(() => {
  let assets;
  function loadLeaflet() {
    if (!assets) {
      const css = document.createElement("link");
      css.rel = "stylesheet";
      css.href = "vendor/leaflet/leaflet.css";
      const script = document.createElement("script");
      script.src = "vendor/leaflet/leaflet.js";
      assets = Promise.all([css, script].map(el => new Promise((resolve, reject) => {
        el.onload = resolve;
        el.onerror = reject;
        document.head.append(el);
      }))).catch(err => {
        css.remove();
        script.remove();
        assets = null;
        throw err;
      });
    }
    return assets;
  }

  window.openReportMap = async (point, onApply) => {
    const dlg = document.createElement("dialog");
    dlg.id = "mapPicker";
    dlg.setAttribute("aria-labelledby", "mapHeading");
    dlg.innerHTML = `
      <div class="dh">
        <h2 id="mapHeading">Место происшествия</h2>
        <button type="button" class="iconbtn" aria-label="Закрыть карту" autofocus>×</button>
      </div>
      <div class="map-content">
        <p id="mapHelp">Нажмите на нужное место или подвиньте карту под метку. Для точной настройки используйте стрелки и кнопки масштаба.</p>
        <div class="map-stage">
          <div id="pointCanvas" role="region" aria-label="Карта места происшествия" aria-describedby="mapHelp"></div>
          <span class="map-pin" aria-hidden="true" hidden></span>
        </div>
        <p id="mapState" role="status">Загружаем карту…</p>
        <div class="map-fields">
          <label>Широта<input id="pinLat" inputmode="decimal" autocomplete="off" placeholder="54.63000"></label>
          <label>Долгота<input id="pinLon" inputmode="decimal" autocomplete="off" placeholder="22.57000"></label>
        </div>
        <div class="map-actions">
          <button type="button" id="pinApply" class="primary" disabled>Сохранить метку</button>
          <button type="button" id="pinCancel">Отмена</button>
        </div>
      </div>`;
    document.body.append(dlg);
    let map;
    const find = id => dlg.querySelector("#" + id);
    const lat = find("pinLat"), lon = find("pinLon"), apply = find("pinApply");
    const status = find("mapState");
    const write = (a,b) => {
      lat.value = a.toFixed(6);
      lon.value = b.toFixed(6);
      apply.disabled = false;
    };
    if (point) write(point.lat, point.lon);
    const read = () => {
      const fields = [lat,lon].map(input => input.value.trim().replace(",", "."));
      if (!fields.every(v => /^-?\d+(?:\.\d+)?$/.test(v))) return null;
      const [a,b] = fields.map(Number);
      return Math.abs(a) <= 85.051128 && Math.abs(b) <= 180 ? {lat:a, lon:b} : null;
    };
    for (const input of [lat,lon]) {
      input.oninput = () => { apply.disabled = !read(); };
      input.onchange = () => {
        const pos = read();
        if (pos && map) map.setView([pos.lat,pos.lon], Math.max(15,map.getZoom()), {animate:false});
      };
    }
    dlg.querySelector(".iconbtn").onclick = find("pinCancel").onclick = () => dlg.close();
    dlg.onclose = () => {
      map?.remove();
      dlg.remove();
      document.getElementById("locateReport")?.focus({preventScroll:true});
    };
    apply.onclick = () => {
      const value = read();
      if (!value) return;
      onApply(value);
      dlg.close();
    };
    dlg.showModal();
    try {
      await loadLeaflet();
      if (!dlg.open) return;
      const L = window.L;
      const initial = read();
      map = L.map(find("pointCanvas"), {
        center: initial ? [initial.lat, initial.lon] : [54.631,22.571],
        zoom: initial ? 17 : 13, minZoom: 3, maxZoom: 19, keyboardPanDelta: 25,
        zoomControl:false, attributionControl:false, doubleClickZoom:false,
        maxBounds:[[-85,-180],[85,180]], maxBoundsViscosity:1,
        zoomAnimation:false, fadeAnimation:false, inertia:false
      });
      L.control.zoom({zoomInTitle:"Приблизить",zoomOutTitle:"Отдалить"}).addTo(map);
      L.control.attribution({prefix:false}).addTo(map);
      const tiles = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom:19, noWrap:true, referrerPolicy:"origin",
        attribution:'© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap</a>'
      });
      const pin = dlg.querySelector(".map-pin");
      pin.hidden = !initial;
      status.textContent = initial ? "" : "Выберите точку на карте.";
      const select = () => {
        const center = map.getCenter();
        write(center.lat,center.lng);
        pin.hidden = false;
        status.textContent = "";
      };
      map.on("moveend", select);
      map.on("click", event => {
        map.panTo(event.latlng, {animate:false});
        select();
      });
      tiles.on("tileerror", () => {
        status.textContent = "Не удалось загрузить часть карты. Можно ввести координаты вручную.";
      });
      tiles.addTo(map);
    } catch {
      status.textContent = "Карта недоступна. Введите координаты или укажите адрес в тексте обращения.";
      dlg.querySelector(".map-stage").hidden = true;
    }
  };
})();
