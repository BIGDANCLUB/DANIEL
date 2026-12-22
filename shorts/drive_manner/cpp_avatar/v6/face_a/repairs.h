#pragma once
namespace atelier::face_a {
// Every lock has its own contiguous pair of regular grid patches. Retain
// the root of each cheek wisp and taper it at the temple. Do not trim a
// longer lock or touch any of the strands in front of the eyebrows.
void shortEnds(Part &part){
    for(auto &[mat,m]:part.primitives){
        if(m.idx.empty())continue;
        vector<unsigned> dst;
        size_t i=0;
        while(i<m.idx.size()){
            const size_t start=i;
            unsigned first=m.idx[i],last=first;
            do {
                for(int j=0;j<3;j++)last=max(last,m.idx[i++]);
            }while(i<m.idx.size()&&m.idx[i]<=last);
            auto &points=m.pts;
            V tip=points.at(last).p;
            // Only the fine high loop whose base starts near (9,13,17).
            // Its lower half, and all full-length locks, stay at A's samples.
            V root=points.at(first).p;
            if(part.name=="06 / Hair frame" && (mat==hair||mat==locks) && abs(tip.x)>55. &&
               tip.z<-20. && tip.y>119. && tip.y<121. &&
               abs(root.x)<12. && root.z>11. && root.z<18. && root.y<16.){
                for(unsigned a=first;a<=last;a++){
                    V &p=points.at(a).p;
                    double tuck=smooth(11.,16.,abs(p.x))*smooth(32.,23.,abs(p.x))*smooth(25.,15.,p.y);
                    p.y+=.62*tuck;
                    p.z-=2.4*tuck;
                }
            }
            bool shortTip=tip.y>122.&&tip.y<139.&&abs(tip.x)<35.&&abs(tip.x)>22.&&tip.z>33.;
            if(!shortTip){
                dst.insert(dst.end(),m.idx.begin()+start,m.idx.begin()+i);
                continue;
            }
            unsigned stride=max({m.idx[start],m.idx[start+1],m.idx[start+2]})-first;
            if(!stride||(last-first+1)%stride)throw runtime_error("Unexpected wisp topology");
            unsigned cut=last;
            for(unsigned r=first;r<=last;r+=stride){
                V mid{};
                for(unsigned j=0;j<stride;j++)mid+=points[r+j].p;
                mid=mid*(1./stride);
                double t=smooth(106.8,114.1,mid.y);
                for(unsigned j=0;j<stride;j++)points[r+j].p=mix(points[r+j].p,mid,.988*t);
                if(t==1.){cut=r+stride-1;break;}
            }
            for(size_t t=start;t<i;t+=3)
                if(max({m.idx[t],m.idx[t+1],m.idx[t+2]})<=cut)
                    dst.insert(dst.end(),m.idx.begin()+t,m.idx.begin()+t+3);
        }
        m.idx.swap(dst);
    }
}
// Match the adjacent roots over the exposed, untextured underlayer.
// The strip is confined to the part itself, below A's highest silhouette.
void roots(){
    Part &p=section("04 /");
    swap(p,parts.back());
    static const Curve seam{{-15.,11.76},{-8.,10.36},{0.,10.59},{4.,10.98},
                       {8.,12.06},{12.,12.99},{16.,13.94},{20.,15.74},
                       {24.,17.08},{28.,18.56},{32.,20.37},{36.,26.02}};
    for(int side:{-1,1}){
        grid(locks,18,48,[&](double u,double v){
            double z=mix(-14.,35.,v);
            double x=u*19.;
            double a=-.48+.16*sin(z*.32)-.016*z;
            double rise=(1.-exp(-.41*x))*(.983+.29*smooth(4.,14.,z));
            double crest=.16*sin(.87*z+.29*x+side)*smooth(0.,2.,x);
            double y=seam(z)-rise+.0105*x*x+crest+1.76*sq(smooth(10.,19.,x));
            y+=1.16*smooth(-4.,-14.,z)+1.9*smooth(24.,35.,z);
            V pos{a+side*x,y,z};
            Pt q(pos,white,hairU(side<0?3:10,.028+.94*v),hairV(3.+x));
            double flow=z-.11*x+.39*sin(z*.59+side)+.18*side;
            double part=.086*bell(x,0.,.673);
            double reflection=.217+.0054*(z+4.)+.068*sin(.951*flow)+.018*sin(flow*1.95);
            double rear=mix(-.18,.095,smooth(-10.,2.8,z))+.024*sin(flow*.98);
            double angle=mix(rear,reflection+part,smooth(-1.,6.1,z));
            q.n=unit({side*(.018*x-.19*exp(-x*.61)),-1.,angle});
            return q;
        },side);
    }
    swap(p,parts.back());
}
void lining(){
    // Dark steps seen from behind are the unlit inward side of the
    // face-framing locks. Carry the neighbouring colour into their return.
    for(auto &v:section("06 /").primitives.at(hair).pts){
        V p=v.p;
        double a=smooth(19.,34.,p.y)*smooth(82.,50.,p.y)*smooth(26.,37.,p.z)*smooth(18.,34.,abs(p.x));
        double b=smooth(34.,57.,abs(p.x))*smooth(68.,98.,p.y)*smooth(125.,112.,p.y)
                *smooth(-34.,-18.,p.z)*smooth(25.,7.,p.z);
        double u=fmod(v.u*variants,1.);
        V reflected=mix(rgb(0x251f2d),rgb(0x715550),.72*bell(u,.78,.234));
        reflected+=V{12.,10.,17.}*bell(p.y,49.,5.)*sin(u*pi);
        v.c=mix(v.c,reflected,a);
        v.c=mix(v.c,rgb(0x211d2b),.76*b);
    }
}
void lidReturns(){
    // Close the exposed vertical edge of the upper and lower covers at
    // each inner corner. The new column has the same x and y as the lid,
    // so it is edge-on in front. Copy every morph at the shared edge.
    for(int side:{1,-1}){
        const int id=side==1?22:23;
        Mesh &m=section(to_string(id)+" /").primitives.at(complexion);
        constexpr int cols=43,rows=11;
        if(m.pts.size()!=2*cols*rows)throw runtime_error("A inner corners");
        for(int half=0;half<2;half++){
            unsigned base=m.pts.size();
            for(int j=0;j<rows;j++){
                unsigned a=(half*rows+j)*cols;
                Pt end=m.pts.at(a);
                end.p.z-=1.47;
                m.pts.push_back(end);
                for(auto &key:expressions[id]){
                    auto &offsets=key.offsets[complexion];
                    if(offsets.count(a))offsets[base+j]=offsets.at(a);
                }
                if(j==rows-1)continue;
                unsigned b=a+cols,c=base+j,d=c+1;
                if((half==0)==(side>0))m.idx.insert(m.idx.end(),{a,b,c,b,d,c});
                else m.idx.insert(m.idx.end(),{a,c,b,b,c,d});
            }
        }
    }
}
// When a smiling closure and a blink add together the two displacements
// can carry the lower cover behind the iris. Reuse its own interior grid,
// recessed for every single expression. Only the shared, over-closed part
// gets a little more depth. No original point, UV or morph is moved.
void lowerLidLining(){
    for(int id:{22,23}){
        auto &m=section(to_string(id)+" /").primitives.at(complexion);
        constexpr int x0=4,x1=34,y0=2,y1=6;
        const unsigned base=m.pts.size();
        if(base!=968)throw runtime_error("Unexpected lid return");
        auto source=[](int x,int y){return (11+y)*43+x;};
        auto extra=[&](int x,int y){return base+(y-y0)*(x1-x0+1)+x-x0;};
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
            unsigned a=source(x,y),b=extra(x,y);
            Pt q=m.pts.at(a);
            q.p.z-=.56;
            m.pts.push_back(q);
            double amount=.50*smooth(x0,7.,x)*smooth(x1,26.,x)
                            *smooth(y0,3.,y)*smooth(6.3,4.1,y);
            for(auto &key:expressions[id]){
                auto &v=key.offsets[complexion];
                V d=v.count(a)?v.at(a):V{};
                if(key.name=="happy"||key.name=="smilingEyes"||
                   key.name=="blinkLeft"||key.name=="blinkRight")d.z+=amount;
                v[b]=d;
            }
            if(x==x0||y==y0)continue;
            unsigned tl=extra(x-1,y-1),tr=tl+1,bl=b-1;
            if(id==22)m.idx.insert(m.idx.end(),{tl,bl,tr,tr,bl,b});
            else m.idx.insert(m.idx.end(),{tl,tr,bl,tr,b,bl});
        }
    }
}
// At rest this narrow return folds inside the lid. When the lashes
// meet, unfold it backwards to close the temporal edge of the cover.
void outerCorners(){
    for(int id:{22,23}){
        Mesh &m=section(to_string(id)+" /").primitives.at(complexion);
        for(int half=0;half<2;half++){
            unsigned base=m.pts.size();
            for(unsigned j=0;j<3;j++){
                unsigned a=(half*11+8+j)*43+42;
                Pt end=m.pts.at(a);
                double fold=id==22?-.026:.026;
                end.p.x+=fold;
                end.p.z+=.021;
                m.pts.push_back(end);
                for(auto &key:expressions[id]){
                    auto &v=key.offsets[complexion];
                    V d=v.count(a)?v.at(a):V{};
                    if(key.name=="blinkLeft"||key.name=="blinkRight"||
                       key.name=="happy"||key.name=="smilingEyes"||key.name=="closedSmile"){
                        d.x-=fold;
                        d.z-=1.101;
                    }
                    v[base+j]=d;
                }
                if(j==2)continue;
                unsigned b=a+43,c=base+j,d=c+1;
                if((half==0)==(id==22))m.idx.insert(m.idx.end(),{a,c,b,b,c,d});
                else m.idx.insert(m.idx.end(),{a,b,c,b,d,c});
            }
        }
    }
}
// The lowest latitude of A has a small open loop, visible from below
// during large jaw motion. Use a copy of its exact ring, including every
// morph delta, to bridge inside the rim without widening the silhouette.
void chinClosure(){
    auto &m=section("01 /").primitives.at(complexion);
    constexpr unsigned w=89,b=17,start=(w-1)*w,rear=w*w+(w-1)*b;
    if(m.pts.size()!=w*(w+b))throw runtime_error("Unexpected chin loop");
    vector<unsigned> loop;
    for(unsigned j=0;j<w;j++)loop.push_back(start+j);
    for(unsigned j=1;j<b-1;j++)loop.push_back(rear+j);
    unsigned center=m.pts.size();
    Pt mid=m.pts.at(start+w/2);
    mid.p=mid.bind=mix(mid.p,m.pts.at(rear+b/2).p,.5);
    m.pts.push_back(mid);
    for(auto a:loop){
        Pt q=mid;
        q.p=q.bind=m.pts.at(a).p;
        m.pts.push_back(q);
    }
    for(auto &k:expressions[1]){
        auto &v=k.offsets[complexion];
        v[center]=(v[start+w/2]+v[rear+b/2])*.5;
        for(unsigned j=0;j<loop.size();j++)v[center+1+j]=v[loop[j]];
    }
    unsigned n=loop.size();
    for(unsigned j=0;j<n;j++)m.idx.insert(m.idx.end(),{center,center+1+j,center+1+(j+1)%n});
}
void repairs(){
    chinClosure();
    shortEnds(section("06 /"));
    shortEnds(section("07 /"));
    // Recess only the dark, untextured underlayer where it crosses the
    // two banks of the part. The crown, fringe, and hairline stay put.
    for(auto &q:section("04 /").primitives.at(hair).pts){
        V p=q.p;
        double t=smooth(16.,6.,abs(p.x))*smooth(32.,18.,p.y);
        q.p.y+=3.24*t;
        q.p.z-=1.64*t;
    }
    // Tuck the flat return behind the lobe, only where it came
    // forward of the existing outer lock in the true side view.
    for(auto &q:section("04 /").primitives.at(ends).pts){
        V p=q.p;
        double ear=smooth(105.,118.,p.y)*smooth(146.,129.,p.y)
                  *smooth(-29.,-16.,p.z)*smooth(0.,-9.,p.z)*smooth(24.,37.,abs(p.x));
        q.p.z-=4.17*ear;
        q.p.x*=1.-.074*ear;
    }
    // In A, the fine edge accents start above the surface of two
    // locks. From the rear their first few samples cross into a fork.
    // Recess only that end of the ink; keep both locks as modelled.
    for(auto prefix:{"06 /","07 /"}){
        for(auto &q:section(prefix).primitives.at(ends).pts){
            V p=q.p;
            double t=smooth(12.,6.,abs(p.x))*smooth(21.,19.,p.y)
                    *smooth(11.,14.,p.z)*smooth(39.,35.,p.z);
            q.p.y+=.79*t;
            q.p.z-=.31*t;
        }
    }
    // The first and last accents cross at the part. Keep the six
    // strokes in between, and every accent below the crown, intact.
    auto &strokes=section("07.5 /").primitives.at(ends).pts;
    constexpr unsigned stroke=2*39;
    if(strokes.size()!=16*stroke)throw runtime_error("Unexpected stroke count");
    for(unsigned side:{0u,7u,8u,15u})for(unsigned i=0;i<stroke;i++){
        Pt &q=strokes.at(side*stroke+i);
        V p=q.p;
        if(side%8==0){
            double tip=smooth(13.,8.5,abs(p.x))*smooth(22.,19.,p.y)*smooth(29.,31.,p.z);
            q.p.y+=.51*tip;
            q.p.z-=.22*tip;
        }else{
            double tip=smooth(17.,13.,abs(p.x))*smooth(23.,20.,p.y)*smooth(25.,27.2,p.z);
            q.p.y+=.72*tip;
            q.p.z-=.29*tip;
        }
    }
    roots();
    lining();
    lidReturns();
    lowerLidLining();
    outerCorners();
    auto &head=section("01 /");
    // Inverted-hull ink is only needed at the silhouette. Set it just
    // inside the bridge so it doesn't trace a second line across the eye.
    for(auto &q:head.primitives.at(ink).pts){
        V p=q.bind;
        q.p.z-=2.46*smooth(18.,6.,abs(p.x))*smooth(87.,100.,p.y)*smooth(122.,113.,p.y)*smooth(28.,40.,p.z);
    }
    for(auto &[id,m]:head.primitives)if(materials[id].name=="Minase | jaw outline"){
        for(auto &key:expressions[1])for(auto &[i,d]:key.offsets[id]){
            V p=m.pts.at(i).p;
            double open=smooth(.1,4.,v5::openings.at(key.name));
            d.z-=2.4*open*smooth(13.1,5.1,abs(p.x))*smooth(124.,130.,p.y)*smooth(153.,145.,p.y);
        }
    }
}
} // namespace atelier::face_a
