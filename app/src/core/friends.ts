/** Who goes with each song of the children's mode: the file names in assets/kids (Fluent Emoji, by Microsoft, MIT) */
const WHO: Record<string, string> = {
  'claro-de-luna': 'full_moon_face',
  cucu: 'bird',
  'cuco-burro': 'donkey',
  'gato-tejado': 'cat',
  'nick-nack': 'dog_face',
  estrellita: 'star',
  'hansel-gretel': 'candy',
  'santos-faciles': 'trumpet',
  martinillo: 'alarm_clock',
  corderito: 'ewe',
  atardecer: 'sun_with_face',
  'tres-notas': 'locomotive',
  pajarito: 'dove',
  abejita: 'honeybee',
  'adios-invierno': 'tulip',
  duende: 'mushroom',
  copo: 'snowflake',
  'gallo-muerto': 'rooster',
  'trencito-suabo': 'railway_car',
  'duque-york': 'castle',
  avinon: 'butterfly',
  'fuente-clara': 'fountain',
  'granja-pepito': 'cow_face',
  'gloria-aleluya': 'party_popper',
  hejo: 'cloud_with_rain',
  hans: 'top_hat',
  aranita: 'spider',
  'llueve-pastora': 'umbrella_with_rain_drops',
  naranjas: 'tangerine',
  polly: 'teapot',
  patitos: 'duck',
  'montana-vendra': 'horse_face',
  pajaros: 'front-facing_baby_chick',
  zorro: 'fox',
  alouette: 'baby_chick',
  'copa-arbol': 'deciduous_tree',
  humpty: 'hatching_chick',
  mambru: 'drum',
  comadreja: 'otter',
  ratoncito: 'mouse_face',
  chinche: 'lady_beetle',
  farolillo: 'red_paper_lantern',
  cumpleanos: 'birthday_cake',
  mananitas: 'sunflower',
  cucaracha: 'cockroach',
  'si-fuera-pajaro': 'swan',
  labrador: 'tractor',
  lavanda: 'hyacinth',
  'oh-susana': 'banjo',
  'todos-los-anos': 'wrapped_gift',
  'angel-del-cielo': 'smiling_face_with_halo',
  'ha-nacido': 'glowing_star',
  'jingle-bells': 'sled',
  tannenbaum: 'christmas_tree',
  campanita: 'bell',
  'venid-ninos': 'penguin',
  'san-nicolas': 'santa_claus',
  'venid-pastores': 'candle',
  'tres-barcos': 'sailboat',
  'oda-alegria': 'rainbow',
};
/** For the songs that the family brings, and any other */
const ANY = ['bear', 'elephant', 'whale', 'raccoon', 'hedgehog', 'owl', 'pig_face'];
const PICS = import.meta.glob('../assets/kids/*.webp', {
  eager: true,
  query: '?url',
  import: 'default',
}) as Record<string, string>;
/** What can be won as a sticker: all of them but the signs of the pages */
const SIGNS = ['books', 'gear', 'musical_notes', 'trophy', 'cloud', 'sun_behind_cloud'];
export const STICKERS = Object.keys(PICS)
  .map((k) => k.slice('../assets/kids/'.length, -'.webp'.length))
  .filter((x) => !SIGNS.includes(x));
export const pic = (name: string) => PICS[`../assets/kids/${name}.webp`];
export const seed = (id: string) => {
  let h = 2166136261;
  for (const c of id) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return h >>> 0;
};
export const friend = (id: string) => pic(WHO[id] ?? ANY[seed(id) % ANY.length]);
export const FRIENDS = WHO;
