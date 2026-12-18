const HalaPlaces = (() => {
    const pending = new Map();
    const country = document.getElementById('country');
    const input = document.getElementById('birthplace');
    const message = document.getElementById('searchMessage');
    const display = Intl.DisplayNames ? new Intl.DisplayNames(['en'], {type:'region'}) : null;
    let revision = 0;
    let download;

    function receive(key, rows) {
        pending.get(document.currentScript)?.(rows);
    }

    function load(key) {
        const script = document.createElement("script");
        return new Promise((resolve, reject) => {
            script.src = './' + placeFolder + '/' + key + '.js';
            pending.set(script, resolve);
            script.onerror = reject;
            script.onload = () => reject(new Error('Missing city records'));
            document.head.append(script);
        }).finally(() => { pending.delete(script); script.remove?.(); });
    }

    async function changeCountry() {
        download?.abort();
        const id = ++revision;
        const keys = placeRoutes[country.value];
        cities.length = 0;
        input.value = '';
        input.dispatchEvent(new Event('input'));
        input.disabled = true;
        const hint = keys ? 'Loading cities...' : 'Choose a country first.';
        message.textContent = hint;
        if (!keys) return;
        try {
            if (!keys.length) {
                message.textContent = 'Loading the extended city list (38 MB)...';
                download = new AbortController();
                const rows = await extendedCities(country.value, download.signal);
                if (id !== revision) return;
                if (!rows.length) throw new Error('No matches');
                for (const row of rows) cities.push(row);
            }
            for (const key of keys) {
                const rows = await load(key);
                if (id !== revision) return;
                cities.push(...rows);
            }
            input.disabled = document.getElementById('manualLocation').checked;
            document.getElementById('extend').hidden = !keys.length;
            message.textContent = 'Search by city or region.';
        } catch {
            if (id !== revision) return;
            cities.length = 0;
            country.value = '';
            message.textContent = 'Select the country again to retry, or enter coordinates manually.';
        }
    }

    const labels = Object.keys(placeRoutes).map(code => {
        const name = /^[A-Z]{2}$/.test(code) ? display?.of(code) || code : code;
        return [name || 'Other',code];
    });
    labels.sort(([a],[b]) => a.localeCompare(b));
    for (const [name,code] of labels) country.add(new Option(name,code));
    country.addEventListener('change', changeCountry);
    input.disabled = true;
    return {receive};
})();

// Scan the original GeoNames export only on request. Decode complete city
// rows incrementally so a phone never has to evaluate the entire script.
async function extendedCities(country, signal) {
    const response = await fetch('./hala-data.js', {signal});
    if (!response.ok || !response.body) throw new Error('Data unavailable');
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    const marker = 'const cities=[';
    const results = [];
    let buffer = '', started = false;

    try {
        while (true) {
            const {done, value} = await reader.read();
            if (done) throw new Error('Incomplete city data');
            buffer += decoder.decode(value, {stream:true});
            if (!started) {
                const start = buffer.indexOf(marker);
                if (start < 0) {
                    buffer = buffer.slice(-marker.length);
                    continue;
                }
                buffer = buffer.slice(start + marker.length);
                started = true;
            }

            const end = buffer.indexOf(']];');
            const boundary = end >= 0 ? end : buffer.lastIndexOf('],[');
            if (boundary < 0) continue;
            const batch = JSON.parse('[' + buffer.slice(0, boundary + 1) + ']');
            for (const row of batch) {
                if (row[5].startsWith(country + '.')) results.push(row);
            }
            if (end >= 0) return results;
            buffer = buffer.slice(boundary + 2);
        }
    } finally {
        await reader.cancel().catch(() => {});
    }
}
