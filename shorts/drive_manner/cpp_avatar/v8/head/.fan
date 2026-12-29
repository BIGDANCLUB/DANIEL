    # Six aligned paths from the part to the hollow behind the ear. The three
    # columns are lateral run, height and depth. Interpolate across the part first.
    span=(0,.085,.19,.32,.44,.56,.68,.8,.9,1.)
    fan_table=[
        (-.65, 0,50,106, 21,43,108, 47,50,110, 72,69,112, 90,99,107, 102,131,90, 111,164,57, 115,192,10, 117,221,-40, 114,247,-74),
        (0,    0,44,100, 23,37,101, 49,43,102, 76,61,102, 95,87,96, 110,118,80, 122,149,51, 129,180,9, 126,211,-42, 120,246,-81),
        (1,    0,34,87, 24,27,88, 50,33,89, 79,50,86, 99,75,77, 118,105,61, 130,138,34, 134,174,-4, 130,210,-58, 120,252,-91),
        (2,    0,26,70, 25,20,72, 52,26,73, 82,41,67, 105,65,56, 122,96,40, 135,130,14, 139,170,-22, 133,209,-69, 119,258,-101),
        (3,    0,20,51, 25,16,53, 53,21,51, 84,36,46, 109,59,34, 126,88,12, 137,126,-14, 141,167,-44, 133,208,-84, 118,264,-111),
        (4,    0,16,29, 26,13.7,30, 54,18.4,28, 85,33,22, 109,55,9, 127,84,-13, 139,122,-36, 141,166,-66, 132,209,-99, 117,270,-121),
        (5,    0,14,6, 26,12.8,7, 54,17.9,4, 84,32,-4, 108,53,-20, 126,81,-40, 138,120,-60, 139,166,-84, 129,212,-112, 116,276,-131),
        (5.67, 0,14,-12, 26,13.6,-11, 53,19,-15, 83,33,-24, 106,54,-38, 122,81,-56, 133,120,-75, 134,166,-98, 126,212,-131, 113,281,-145)]
    cross=Curve(fan_table)
    @lru_cache(None)
    def rail(v):
        return Curve([(t,*p) for t,p in zip(span,np.array(cross(v)).reshape(-1,3))])
    def fan(s,t,q,h):
        x,y,z=rail(q)(t)
        root=mix(10,3,smooth((q+.5)/5.8))
        x=s*x+mix(root,-6.,1-(1-t)**4)
        n=norm(np.array((x+5,.9*(y-155),z+7)))
        return tuple(np.array([x,y,z])+h*n)
    for s in (-1,1):
        for i in range(6):
            def crown(t,u,w):
                taper=.006+.994*(1-smooth((t-.79)/.21))
                q=i+u*.547*taper
                h=(w*(4.21+.71*(i%2))+.49*(i%2))*(.22+.78*smooth(t*11))
                h*=(1-.21*smooth((q-3.3)/1.8))
                x,y,z=fan(s,t,q,h*taper)
                return x,y,z
            m=lock('Temple.%d.%d'%(s,i),crown,20,8,reverse=s<0,bone="fall",ao=.96)
            m.colors=[(a*(.49+.51*smooth(v*6)),l,rnd) for (a,l,rnd),(_,v) in zip(m.colors,m.uv)]
        # Short secondary layers fan over the back, with both ends hidden in the fall.
        for i in range(3):
            def ridge(t,u,w):
                y=21+34*i+(273+21*i)*t**1.5
                spread=.007+.993*wave(t)**.68
                a=1.22-.151*i+.073*u*spread+.035*wave(t)
                d=-5+12*smooth(t*3.3)-11*smooth((t-.6)/.4)+2.7*w*spread
                return fallpoint(y,s*a,d)
            lock('Crown run.%d.%d'%(s,i),ridge,16,6,reverse=s>0,bone="fall")
