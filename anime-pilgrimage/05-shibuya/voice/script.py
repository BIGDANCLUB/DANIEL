"""Narration of the Shibuya guide (film 5). Marks as in film 4: "|" next subtitle, *...* highlighted, {spoken~written}.
  python3 script.py <model folder> [speed] [voice]   -> lines/*.wav + lines/lines.json (then run mix.py)"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../voice')
sp = importlib.util.spec_from_file_location('script4', HERE + '/../../04-slamdunk-long/voice/script.py'); s4 = importlib.util.module_from_spec(sp); sp.loader.exec_module(s4); spoken, captions = s4.spoken, s4.captions
SAY = {'Shibuya': '[Shibuya](/ʃˈibujˌɑ/)', 'Shinjuku': '[Shinjuku](/ʃˈinʤukˌu/)', 'Jujutsu': '[Jujutsu](/ʤˈuʤˌutsu/)', 'Kaisen': '[Kaisen](/kˈIsˌɛn/)', 'Meiji': '[Meiji](/mˈAʤi/)',
       'Hachiko': '[Hachiko](/hˈɑʧikˌO/)', 'Dogenzaka': '[Dogenzaka](/dˌOɡɛnzˈɑkɑ/)', 'Miyamasuzaka': '[Miyamasuzaka](/mˌijɑmɑsuzˈɑkɑ/)', 'Udagawa': '[Udagawa](/ˌudɑɡˈɑwɑ/)', 'Hikarie': '[Hikarie](/hɪkˈɑɹiˌA/)', 'Tokyu': '[Tokyu](/tˈOkju/)',
       'Toyoko': '[Toyoko](/tˈOjOkˌO/)', 'Tange': '[Tange](/tˈɑŋɡA/)', 'Kenzo': '[Kenzo](/kˈɛnzO/)', 'Harajuku': '[Harajuku](/hˌɑɹɑʤˈuku/)', 'Sendai': '[Sendai](/sˈɛndˌI/)', 'Izumi': '[Izumi](/ɪzˈumi/)', 'Chuo': '[Chuo](/ʧˈuO/)', 'Jozenji': '[Jozenji](/ʤˈOzɛnʤi/)', 'Masamune': '[Masamune](/mˌɑsɑmˈunA/)', 'Okamoto': '[Okamoto](/ˌOkɑmˈOtO/)', 'Taro': '[Taro](/tˈɑɹO/)', 'Ginza': '[Ginza](/ɡˈɪnzɑ/)', 'Fuji': '[Fuji](/fˈuʤi/)', 'Fukutoshin': '[Fukutoshin](/fˌukutˈOʃɪn/)', 'kyu': '[kyu](/kjˈu/)', 'Akita': '[Akita](/ˈɑkitˌɑ/)', 'jingumae': '[jingumae](/ʤˈɪŋɡumˌaA/)'}
LINES = [
    ('o1', "This is *Shibuya.*| Not a set, not a drawing.| A *real place,* in the middle of Tokyo."),
    ('o2', "*Jujutsu Kaisen* carried its name| to fans *all over the world.*| Today, we fly the *actual streets.*"),
    ('o3', "Take the buildings away,| and you find its secret:| a *valley.*"),
    ('o4', "Every hill runs *down* to the station."),
    ('o5', "Put the city back,| and it climbs *{two hundred and thirty meters~230 meters}* into the sky."),
    ('o6', "Beyond it, a forest *planted by hand,*| and the towers of *Shinjuku.*"),
    ('o7', "*Eight real stops,*| and you can visit every one.| *Let's fly.*"),
    # the valley
    ('v1', "Start with the *shape* of the place.| Shibuya is a *bowl,*| and the station sits at the bottom."),
    ('v2', "Down here, you stand about *{fifteen~15} meters* above the sea.| Walk west, up *Dogenzaka,* and you reach *{thirty-six~36}.*| Go east, up *Miyamasuzaka,* and it's *{thirty-two~32}.*"),
    ('v3', "Water did this.| The *Shibuya River* and a smaller stream, the *Udagawa,*| met right beside today's station."),
    ('v4', "Both now run *under the streets* here.| So most visitors never notice| they are walking *on top of a river.*"),
    ('v5', "It explains a famous puzzle, too.| The *Ginza Line* is a subway,| yet in Shibuya it arrives on the *third floor.*| The train stays level.| The ground *drops away.*"),
    ('v6', "Now, why do anime fans come?| Shibuya is a major setting in *Jujutsu Kaisen,*| and people love to stand in streets they already know.| We'll leave the story to the series.| *This is the city itself.*"),
    # 1 the crossing and Hachiko
    ('a1', "*Stop one.* The *Scramble Crossing.*"),
    ('a2', "It has worked this way since *{nineteen seventy-three~1973}.*| Every car stops at once,| and people walk in *every direction.*"),
    ('a3', "The long diagonal is about *{thirty-six~36} meters.*| At the busiest moments,| as many as *{three thousand~3,000} people* are said to cross| on a *single green light.*"),
    ('a4', "And somehow, almost nobody bumps into anybody.| Watch it once from above,| then *walk it* with the crowd."),
    ('a5', "On the station side, look for a small bronze dog.| This is *Hachiko,* an Akita."),
    ('a6', "His owner, a professor, died in *{nineteen twenty-five~1925}.*| Hachiko kept coming back to the station| for almost *ten years.*"),
    ('a7', "The first statue went up in *{nineteen thirty-four~1934},*| and Hachiko was *there to see it.*| It was melted down during the war.| The one you meet today dates from *{nineteen forty-eight~1948}.*"),
    ('a8', "It is still the place to say:| *let's meet at Hachiko.*"),
    # 2 Scramble Square
    ('b1', "Look up. *Stop two* is hard to miss.| *Shibuya Scramble Square,*| about *{two hundred and thirty~230} meters* tall, opened in *{twenty nineteen~2019}.*"),
    ('b2', "It stands *directly over the station.*| So you can step off a train,| ride up, and walk out under the *open sky.*"),
    ('b3', "The roof is an outdoor deck called *Shibuya Sky.*| Nothing blocks the view,| all *{three hundred and sixty~360} degrees* of it."),
    ('b4', "The crossing shrinks to a *pattern of white lines.*| Tokyo Tower stands to the east,| and on a clear day, *Mount Fuji* rises in the west."),
    ('b5', "*Book ahead,* and check the official site.| The hour around *sunset* is the one everybody wants."),
    # 3 Hikarie
    ('c1', "Right next door is *stop three, Hikarie.*| *{Thirty-four~34} floors* up, four floors down,| open since *{twenty twelve~2012}.*"),
    ('c2', "Its real trick is *underground.*| The Toyoko and Fukutoshin lines share platforms| *five floors* below the street."),
    ('c3', "From there, stacked escalators lift you| through the building and out toward the *hill.*| In a valley city, a tower is also a *staircase.*"),
    ('c4', "Shops, a theater, places to eat,| and big windows facing the station.| It's a good spot to *get out of the rain.*"),
    # 4 Shibuya Stream
    ('d1', "Follow the valley south, and the river *comes back.*| *Stop four: Shibuya Stream.*"),
    ('d2', "Trains of the *Toyoko Line* once ran here, above the ground.| When the line moved below in *{twenty thirteen~2013},*| it left behind a long, *empty strip.*"),
    ('d3', "In *{twenty eighteen~2018},* that strip became a tower, small plazas,| and a riverside path about *{six hundred~600} meters* long."),
    ('d4', "The river had almost no water left.| So cleaned, recycled water now runs down the *walls,*| and the stream is *moving again.*"),
    ('d5', "It's five minutes from the loudest corner in Tokyo,| and you can hear *water.*"),
    # 5 109, Dogenzaka, Mark City
    ('e1', "Back across the station, and uphill.| *Stop five* is really three places on *one slope.*"),
    ('e2', "First, the silver cylinder of *Shibuya {one oh nine~109}.*| It opened in *{nineteen seventy-nine~1979},*| and the name is a joke.| In Japanese, ten is *to,* and nine is *kyu.*| Put them together: *Tokyu,* the company that built it."),
    ('e3', "Keep climbing, and this is *Dogenzaka.*| Neon below, narrow lanes on both sides,| and *twenty meters* of climb from bottom to top."),
    ('e4', "Beside it runs *Mark City,*| a long building laid along the hill.| Go in near the station, on an *upper floor.*| Walk straight ahead,| and you come out at *street level* on top of the slope."),
    ('e5', "On the way, stop for the big mural.| *Myth of Tomorrow,* by *Taro Okamoto,*| is *{thirty~30} meters* wide."),
    ('e6', "He painted it in Mexico in the late *{nineteen sixties~1960s}.*| Then it *vanished.*| It turned up in a storage yard in *{two thousand three~2003},*| and since *{two thousand eight~2008},* commuters walk past it every day."),
    # 6 Meiji-jingumae and the forest
    ('f1', "Now north, about *one kilometer.*| *Stop six: {Meiji jingumae~Meiji-jingumae} Station,*| right beside *Harajuku.*"),
    ('f2', "One side of the tracks is all fashion and crepes.| Cross the bridge to the other side,| and the city *goes quiet.*"),
    ('f3', "This is the forest of *Meiji Shrine,* about *{seventy~70} hectares.*| It looks ancient.| It is only about *a century old.*"),
    ('f4', "People from all over Japan| sent roughly *{one hundred thousand~100,000} trees.*| Volunteers planted them by hand,| and the plan was simple:| choose well, and let the forest *look after itself.*"),
    ('f5', "It worked.| Under the trees, you forget| there is a city *on every side.*| Keep your voice low here.| It's a place of *prayer.*"),
    # 7 Shinjuku
    ('g1', "Keep going north, and the towers return.| *Stop seven: Shinjuku.*"),
    ('g2', "Its station is listed as the *busiest in the world,*| with around *three and a half million* people a day| in a *{twenty seventeen~2017}* count."),
    ('g3', "West of the tracks stand the twin towers| of the *Tokyo Metropolitan Government.*| They were designed by *Kenzo Tange,*| and rise about *{two hundred and forty~240} meters.*"),
    ('g4', "Here's the best part.| The observation floor, *{two hundred and two~202} meters* up,| is *free.*| Check the opening days before you go."),
    ('g5', "From up there, look south.| You can trace everything we've flown:| the dark forest, and the lights of *Shibuya* beyond it."),
    # 8 Sendai
    ('h1', "One stop left, and it's *not in Tokyo.*| Take the bullet train north.| *{Three hundred~300} kilometers,* in about *ninety minutes.*"),
    ('h2', "*Stop eight* is *Sendai,*| the biggest city in the northeast.| They call it the *City of Trees.*"),
    ('h3', "The lord *Date Masamune* founded it| in the early *{sixteen hundreds~1600s}.*| His castle stood on this hill,| about *{one hundred and thirty~130} meters* up,| with cliffs on two sides."),
    ('h4', "Down in the center is *Jozenji Avenue,*| with rows of zelkova trees| that turn *gold* in autumn| and carry *lights* in winter."),
    ('h5', "Fans ride the subway to the end of the line,| *{Izumi Chuo~Izumi-Chuo}.*| The city has teamed up with the series,| and put official *manhole covers* near the station."),
    ('h6', "That's what I like about it.| A normal neighborhood, a park, a river,| and a small reason to *look down as you walk.*"),
    # the route and manners
    ('r1', "So, how do you see it all?| Start at *Hachiko.*| Cross with the crowd, climb *Dogenzaka,*| and come back through *Mark City,* past the mural."),
    ('r2', "Then *Hikarie,* and south along the *river.*| That's roughly *two and a half kilometers,*| an easy afternoon."),
    ('r3', "Save *Scramble Square* for sunset.| Do the *forest* in the morning, Shinjuku at night,| and give *Sendai* its own day."),
    ('r4', "A few things to know.| Don't stop in the *middle of the crossing.*| Take your photos from the *pavement.*"),
    ('r5', "Drinking on the street around the station is *banned*| from *{six~6} p.m.* to *{five~5} a.m.,* all year round.| Bins are rare, so *carry your trash.*"),
    ('r6', "And these stops come from news stories and fan guides,| *not an official list.*| Check opening hours before you travel."),
    # goodbye
    ('z1', "That's Shibuya.| A *valley,* a buried *river,*| and a crowd that never quite stops."),
    ('z2', "Which stop would you visit *first?*| Tell us below,| and tell us which city to *map next.*"),
    ('z3', "This is *Anime Flyover.*| See you *in the air.*"),
]
if __name__ == '__main__':
    import voice
    voice.SAY = SAY; voice.LINES = [(k, spoken(s)) for k, s in LINES]; print(sum(len(t.split()) for _, t in voice.LINES), 'words')
    sys.argv = ['voice.py', sys.argv[1], 'lines', HERE + '/lines', sys.argv[3] if len(sys.argv) > 3 else 'am_fenrir', sys.argv[2] if len(sys.argv) > 2 else '1.12']; voice.main()
