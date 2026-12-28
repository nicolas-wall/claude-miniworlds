// Altura del sol (grados) para una fecha, sin pedir la ubicacion: el lugar se estima por la zona horaria del telefono.
const ZONES = {
  'America/Argentina': [-34.6, -58.4], 'America/Buenos_Aires': [-34.6, -58.4], 'America/Montevideo': [-34.9, -56.2], 'America/Santiago': [-33.4, -70.7], 'America/Asuncion': [-25.3, -57.6], 'America/Sao_Paulo': [-23.5, -46.6], 'America/La_Paz': [-16.5, -68.1],
  'America/Lima': [-12, -77], 'America/Bogota': [4.7, -74.1], 'America/Caracas': [10.5, -66.9], 'America/Guayaquil': [-2.2, -79.9], 'America/Mexico_City': [19.4, -99.1], 'America/New_York': [40.7, -74], 'America/Chicago': [41.9, -87.6], 'America/Denver': [39.7, -105], 'America/Los_Angeles': [34, -118.2],
  'Europe/Madrid': [40.4, -3.7], 'Europe/London': [51.5, -.1], 'Europe/Paris': [48.9, 2.3], 'Europe/Rome': [41.9, 12.5], 'Europe/Berlin': [52.5, 13.4],
};
export function place(date = new Date(), tz = Intl.DateTimeFormat().resolvedOptions().timeZone || '') {
  const k = Object.keys(ZONES).find(z => tz === z || tz.startsWith(z + '/')); if (k) return ZONES[k];
  return [0, -date.getTimezoneOffset() / 4];      // zona desconocida: ecuador, con el sol saliendo cerca de las 6 y poniendose cerca de las 18
}
export function sunAltitude(date, [lat, lon] = place(date)) {
  const r = Math.PI / 180, n = date.getTime() / 864e5 + 2440587.5 - 2451545, g = (357.528 + .9856003 * n) * r, l = (280.46 + .9856474 * n + 1.915 * Math.sin(g) + .02 * Math.sin(2 * g)) * r, e = 23.439 * r;
  const ra = Math.atan2(Math.cos(e) * Math.sin(l), Math.cos(l)), dec = Math.asin(Math.sin(e) * Math.sin(l)), ha = ((18.697374558 + 24.06570982441908 * n) * 15 + lon) * r - ra;
  return Math.asin(Math.sin(lat * r) * Math.sin(dec) + Math.cos(lat * r) * Math.cos(dec) * Math.cos(ha)) / r;
}
