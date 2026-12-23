# guilty-dog-christmas-image

[![make.fun · u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![rank](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/kertsada-cyber-crime/guilty-dog-christmas-image/rank.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![reward](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/kertsada-cyber-crime/guilty-dog-christmas-image/reward.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)

One funny picture: a golden retriever caught red-pawed beside a ruined
Christmas dinner, trying very hard to look innocent.

On the left, the Christmas dinner lies ruined — a tilted table, the roast
turkey on the floor with its drumsticks sticking up, gravy and cranberry
sauce everywhere, a tipped wine glass, torn crackers, tinsel dragged
across the floor, a Christmas tree behind it. On the right, the dog sits
upright with wide shifty eyes, ears back, a nervous sweat drop, and a
holly sprig stuck on its head. The evidence gives it away: cranberry
sauce smeared on its muzzle and chin, BOTH front paws bright red, red paw
prints trailing from the mess to the dog, and a gnawed bone at its paw.
A small wooden sign at the bottom says: IT WASN'T ME.

Entry for the make.fun bounty
[Caught Red-Pawed: The Guilty Dog Christmas Picture Contest](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d).

## Run it

```sh
python3 gen_image.py   # redraw entry.png (PIL, deterministic)
python3 test_entry.py  # local gate checks
python3 main.py        # writes /output/entry.png (stdlib-only)
```

`main.py` is stdlib-only and copies the committed `entry.png` to
`/output/entry.png` after validating it is a 1024x1024 PNG of at most
1 MiB, so every run writes byte-identical output with no network access.
