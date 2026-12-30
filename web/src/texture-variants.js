// 打包器和執行期共用。wear 的 RGB 分別儲存顆粒、刮痕、纖維遮罩。
export function textureKind(name) {
  if (name.endsWith('_n')) return 'normal';
  if (name.endsWith('_arm') || name.startsWith('grunge') || name === 'wear') return 'data';
  return 'color';
}

// 兩級 KTX2 均逐位元組相同的法線與 ARM。重新打包後由 texture-test.mjs 核對。
export const sharedMaps = new Map();
function share(source, variants, suffixes = ['_n', '_arm']) {
  for (const name of variants) for (const suffix of suffixes) sharedMaps.set(name + suffix, source + suffix);
}
share('tile_pink', ['tile_blush', 'tile_tan', 'tile_white']);
share('tile_teal', ['tile_gym', 'tile_ochre']);
share('brick_red', ['brick_gym', 'brick_tan']);
share('roof_green', ['roof_brown', 'roof_clay', 'roof_sage', 'roof_slate', 'roof_teal']);
share('white_wall', ['wall_ash', 'wall_blue', 'wall_cream', 'wall_pink', 'wall_white', 'wall_yellow']);
share('bark_palm', ['bark_royal']);
share('concrete', ['wall_grey']);
share('concrete', ['concrete_dark'], ['_n']);
share('grass', ['grass_field']);

// 對應 6_street_textures.py 和 8_campus_textures.py 的 recolor：來源、sRGB、對比、亮度倍率下限。
export const tints = {
  wash_grey: ['aggregate', [132, 132, 127], .55, .5],
  tile_sand: ['tile_pink', [190, 174, 154], .45, .6],
  roof_clay: ['roof_green', [206, 96, 66], .62, .45],
  tile_white: ['tile_pink', [206, 204, 198], .85, .4],
  roof_slate: ['roof_green', [92, 105, 97], .62, .45],
  wall_white: ['white_wall', [212, 207, 200], .42, .55],
  wall_cream: ['white_wall', [206, 190, 160], .42, .55],
  tile_gym: ['tile_teal', [116, 148, 146], .60, .45],
  brick_gym: ['brick_red', [146, 82, 64], .75, .4],
  tile_ochre: ['tile_teal', [206, 169, 116], .24, .6],
  wall_yellow: ['white_wall', [222, 206, 146], .30, .55],
  wall_ash: ['white_wall', [178, 178, 173], .40, .6],
  brick_tan: ['brick_red', [178, 118, 92], .45, .5],
  roof_teal: ['roof_green', [112, 148, 154], .62, .45],
  wall_blue: ['white_wall', [90, 111, 124], .42, .55],
  wall_pink: ['white_wall', [206, 170, 177], .42, .55],
  tile_blush: ['tile_pink', [226, 210, 206], .32, .6],
  bark_royal: ['bark_palm', [158, 158, 148], .30, .6],
  tile_tan: ['tile_pink', [196, 164, 142], .60, .5],
  wall_grey: ['concrete', [166, 165, 160], .55, .5],
  grass_field: ['grass', [92, 112, 48], .95, .3],
};

// 高畫質來源解碼成 RGBA8 後，以 0.30 R + 0.59 G + 0.11 B 計算中位數。
export const median = {
  tile_pink: 127.42, tile_teal: 115.23, brick_red: 84.11, roof_green: 52.65,
  white_wall: 166.82, bark_palm: 147.52, concrete: 119.24, grass: 86.65, aggregate: 124.75,
};
