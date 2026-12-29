"""Narration of the long Slam Dunk film. Each line: key, text. "|" = next subtitle, *...* = highlighted in the subtitle, {spoken~written} = said and written differently.
  python3 script.py <model folder> [speed] [voice]   -> lines/*.wav + lines/lines.json (then run mix.py)"""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../voice')
_ = lambda **k: {w.replace('_', ' ').replace('ZZ', '-'): ' '.join(f'[{a}](/{b}/)' for a, b in zip(w.replace('_', ' ').replace('ZZ', '-').split(' '), ipa.split(' '))) for w, ipa in k.items()}
SAY = {'Kamakura-Koko-Mae': '[Kamakura](/kˌɑmɑkˈuɹɑ/) [Koko](/kˈOkO/) [Mae](/mˈɑA/)', **_(
    Shonan='ʃˈOnˌɑn', Shonen='ʃˈOnˌɛn', Fujisawa='fˌuʤisˈɑwɑ', Fuji='fˈuʤi', Kanagawa='kˌɑnɑɡˈɑwɑ', Kamakura='kˌɑmɑkˈuɹɑ', Enoden='ˈAnOdˌɛn', Ryonan='ɹjˈOnɑn', Akibadai='ˌɑkibɑdˈI', Kugenuma='kˌuɡAnˈumɑ',
    Enoshima='ˌAnOʃˈimɑ', Sagami='sˈɑɡɑmi', Hanamichi_Sakuragi='hˌɑnɑmˈiʧi sˌɑkuɹˈɑɡi', Sakuragi='sˌɑkuɹˈɑɡi', Shohoku='ʃˈOhOkˌu', Nissaka='nˈisɑkˌɑ', Sendoh='sˈɛndO', Uozumi='uˈOzumi', Shichirigahama="ʃˌiʧiɹiɡɑhˈɑmɑ", Sakanoshita='sˌɑkɑnOʃˈitɑ', Yuigahama='jˌuiɡɑhˈɑmɑ',
    Fumihiko_Maki='fˌumihˈikO mˈɑki', Hiratsuka='hiɹˈɑtsukɑ', Kainan='kˈInɑn', Takezato='tˌɑkAzˈɑtO', Bellmare='bˌɛlmˈɑɹA', Hiroshima='hˌiɹOʃˈimɑ', Ishida='ˈiʃidɑ', Sannoh='sˈɑnnO', Yuki_Onsen='jˈuki ˈOnsɛn', Akita='ˈɑkitɑ', Noshiro='nˈOʃiɹO', Kogyo='kˈOɡjO', Takehiko_Inoue='tˌɑkˈAhikO inˈOuA')}
LINES = [
    # opening
    ('o1', "This scene from *Slam Dunk?*| Here it is *in 3D.*| And this is the *real place.*"),
    ('o2', "The arena from the tournament?| *Real.*"),
    ('o3', "And this quiet beach?| *Real.*"),
    ('o4', "*Hanamichi Sakuragi:* a red-haired rookie,| and a story fans still *cross the world for.*"),
    ('o5', "From a *train by the sea,*| to the arenas of *Hiroshima,*| to a basketball town in the *far north.*"),
    ('o6', "Today, we fly to *ten real places.*| The scenes, the towns,| and how to *visit them yourself.*"),
    # Shonan
    ('i1', "This is *Shonan:* a stretch of coast in Kanagawa,| about an hour by train from central Tokyo."),
    ('i2', "The island is *Enoshima.*| Pilgrims have crossed to its shrine for centuries,| long before anyone came here for anime."),
    ('i3', "On clear days, *Mount Fuji* stands across the bay,| almost seventy kilometers away."),
    ('i4', "The beaches on this side call themselves| the birthplace of Japanese *surfing* and *beach volleyball.*| Summer here means sand, salt,| and one very crowded little train."),
    ('i5', "Slam Dunk ran in Weekly Shonen Jump| from *1990 to 1996.*| When the magazine printed its all-time record,| *{six and a half million~6.53 million} copies* of a single issue,| Slam Dunk opened it."),
    ('i6', "The hero is *Hanamichi Sakuragi,*| a red-haired troublemaker who has never played basketball.| He joins the team at *Shohoku High* to impress a girl."),
    ('i7', "Shohoku itself is fictional.| But the world around it is full of places| you can find on a map. *So let's go find them.*"),
    # 1 crossing
    ('a1', "Stop one: *the crossing.*| Kamakura-Koko-Mae, crossing number one."),
    ('a2', "In the anime's opening,| this is where the green train slides past,| with the sea right behind it."),
    ('a3', "And here's the surprise:| this crossing *never appears in the manga.*| It was the anime that made it famous."),
    ('a4', "Around *2013,* fans began arriving| from China, Taiwan, and all over Asia.| After the *2022 movie,* the crowds grew again."),
    ('a5', "How big are they?| One three-month count found an average of| almost *{thirteen hundred~1,300} visitors a day.*| That's a lot of people for one small crossing| in a quiet neighborhood."),
    ('a6', "So if you come: *stay off the road,*| never step onto the tracks,| and let the locals through.| There's a *photo corner* in the park nearby."),
    # 2 Ryonan
    ('b1', "Now look along the platform.| Stop two: *Kamakura-Koko-Mae Station.*"),
    ('b2', "It opened in *1903,* under another name: Nissaka.| One track, one platform,| and in front of it, the whole of Sagami Bay."),
    ('b3', "In Slam Dunk, it appears| as the stop for *Ryonan High.*"),
    ('b4', "And up the slope behind it| is *Kamakura High School.*| Fans say this is the model for Ryonan:| the team of Sendoh and Uozumi."),
    ('b5', "Early in the story, Shohoku travels here| for a practice game.| For Sakuragi, it's his *very first match.*| Same sea outside, completely different rivals inside."),
    ('b6', "It's a working school,| so please enjoy it from the street."),
    # 3 sea wall
    ('d1', "Now let's follow the train east.| This is the *Enoden,* running since 1902:| ten kilometers, fifteen stations."),
    ('d2', "It squeezes between houses, hugs the sea wall,| and for almost a kilometer in total,| it *shares the road with cars.*"),
    ('d3', "We pass the surf at Shichirigahama, round the cape,| and reach stop three:| *the sea wall at Sakanoshita.*"),
    ('d4', "The local newspaper places| *one of the manga's covers* right here.| It's an ordinary piece of concrete,| with a wide view across Yuigahama beach."),
    ('d5', "That's the fun of this kind of trip.| You're not looking for a monument.| *You're looking for an angle.*"),
    # 4 Akibadai
    ('e1', "Next, we leave the coast and fly inland,| over the rooftops of Fujisawa."),
    ('e2', "Stop four: *Akibadai Gymnasium,*| opened in 1984,| designed by the architect *Fumihiko Maki.*"),
    ('e3', "People have compared it to a UFO, and to a beetle.| *The beetle won:* it became the building's mascot."),
    ('e4', "For Slam Dunk fans, this is the model| for the arena in Shohoku's *tournament games:*| the lights, the stands,| and Sakuragi fouling out, again and again."),
    ('e5', "In real life it's a public sports hall.| On a normal day,| people are simply here to play."),
    # 5 Hiratsuka
    ('g1', "To keep up with Shohoku, we turn west:| ten kilometers, across the Sagami River,| to the city of *Hiratsuka.*"),
    ('g2', "Stop five: *Hiratsuka General Gymnasium,*| the setting of the *final league.*"),
    ('g3', "Here, a whole prefecture comes down to four teams:| *Shohoku, Ryonan, Takezato,* and *Kainan,*| the champions for sixteen years in a row.| Only two of them go to the Nationals."),
    ('g4', "Outside, it's all trees and families.| The gym sits in a big public park,| right beside the stadium of Shonan Bellmare,| the local soccer club."),
    ('g5', "And the teams that make it?| They get on a train, and head west.| *A very long way west.*"),
    # 6 Green Arena
    ('h1', "Six hundred and fifty kilometers later: *Hiroshima.*"),
    ('h2', "In Slam Dunk, this is where the *Inter-High* is held,| the national championship every team dreams about."),
    ('h3', "Stop six is right in the middle of the city.| Look for the dark green, oval roof.| At the *Green Arena,* the story holds its *opening ceremony.*"),
    ('h4', "The river is on one side, the castle on the other,| and the Peace Memorial Park is a short walk south.| *Give this city time.*| It deserves much more than a photo stop."),
    # 7 Ishida
    ('k1', "But the game everyone talks about| isn't played downtown."),
    ('k2', "Stop seven is up in the hills:| the *Ishida Memorial Gymnasium,*| at Hiroshima University of Economics."),
    ('k3', "In the manga, one character of the name is changed.| But this is the stage for *Shohoku against Sannoh:*| an unknown team from the coast,| against the best high school team in Japan."),
    ('k4', "It's the longest game in the manga,| and the heart of the 2022 movie, *The First Slam Dunk,*| directed by the author himself, Takehiko Inoue.| How does it end? *We're not telling.*"),
    ('k5', "This is a private campus.| Ask the university first,| and please don't just walk in."),
    # 8 Yuki
    ('l1', "Before a big game, a team needs somewhere to sleep.| So we go twenty kilometers into the mountains,| to stop eight: *Yuki Onsen.*"),
    ('l2', "The legend says this hot spring was discovered| when someone saw a *white heron*| healing its wounds in the water."),
    ('l3', "An inn in this village is said to be| the model for the one where *Shohoku stays.*| It has reportedly closed, so please don't go knocking.| But the river and the hot springs are still here."),
    # 9 Noshiro
    ('n1', "So where do the champions come from?| For that, we cross almost the whole country:| *more than nine hundred kilometers,* to the north."),
    ('n2', "Stop nine: *Noshiro, in Akita,*| a small city on the Sea of Japan."),
    ('n3', "Its technical high school, Noshiro Kogyo,| won *fifty-eight national titles* in basketball.| It's reported to be the model for *Sannoh.*"),
    ('n4', "In 2021 the school merged with another one,| and it has a new name today.| But this is still a basketball town.| It even has a *basketball museum,*| and fans from abroad come to see it."),
    ('n5', "So the greatest rival in Slam Dunk| wasn't pulled out of thin air.| It has a real gym, in a real town,| with real snow outside in winter."),
    # 10 Kugenuma
    ('p1', "And now, all the way back to Shonan,| for the last stop."),
    ('p2', "Stop ten: *Kugenuma Beach,*| said to be the setting of the *final chapter.*"),
    ('p3', "We won't say what happens here.| Only this: after all the noise of the arenas,| the story comes back to the sea."),
    ('p4', "If you do one thing in Shonan, do this.| Walk the beach late in the day,| when Mount Fuji turns into a silhouette."),
    # route and manners
    ('q1', "Want to see it yourself?| The Shonan stops can fit into *one day.*"),
    ('q2', "Start early at the crossing, before the crowds.| Ride the Enoden along the coast,| go inland to Akibadai in the afternoon,| and finish at Kugenuma, *for the sunset.*"),
    ('q3', "And remember: these are neighborhoods,| schools, and train lines first.| *Be the visitor people are glad to see.*"),
    ('q4', "From a crossing by the sea,| to a gym in the snow country, and back again.| *That's the real map of Slam Dunk.*"),
    ('end', "Which anime should we map next?| *Tell us in the comments!*"),
]
spoken = lambda s: re.sub(r'\{([^~]*)~[^}]*\}', r'\1', s).replace('|', '').replace('*', '').replace('3D', 'three D')
def captions(s):
    s = re.sub(r'\{[^~]*~([^}]*)\}', r'\1', s); out, on = [], False
    for p in s.split('|'):
        o = '<b>' if on else ''
        for ch in p.strip():
            if ch == '*': o += '</b>' if on else '<b>'; on = not on
            else: o += ch
        out.append(o + ('</b>' if on else ''))
    return out
if __name__ == '__main__':
    import json, shutil, voice
    voice.SAY = SAY; ALL = [(k, spoken(s)) for k, s in LINES]
    print(sum(len(t.split()) for _, t in ALL), 'words', flush=True)
    if os.environ.get('HOOK'):                                                        # question and answer of the opening, spoken slower and apart
        voice.LINES = [(f'{k}{i}', spoken(p)) for k, s in LINES[:3] for i, p in enumerate(s.split('|'))]; sys.argv = ['voice.py', sys.argv[1], 'lines', HERE + '/hook', 'am_fenrir', '1.0']; voice.main(); sys.exit()
    part, parts = [int(v) for v in os.environ.get('PART', '0/1').split('/')]                     # several processes, one after the other in the list
    voice.LINES = [(k, t) for i, (k, t) in enumerate(ALL) if i % parts == part]; out = f'{HERE}/lines/p{part}'
    sys.argv = ['voice.py', sys.argv[1], 'lines', out, sys.argv[3] if len(sys.argv) > 3 else 'am_fenrir', sys.argv[2] if len(sys.argv) > 2 else '1.12']; voice.main()
