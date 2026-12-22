#pragma once
#include "../../v3/pose.h"
#include <set>

namespace atelier::body {
// Data only. hm08 uses one-based OBJ indices and zero-based indices in
// its targets, bone markers and weight banks. Ignore all proxy faces.
using Quad = array<int,4>;
using Weights = map<int,double>;
struct Source {
    string folder="../base_cc0/";
    vector<V> p;
    vector<Quad> quads;
    map<string,V> markers;
    vector<map<string,double>> influence;
    ifstream input(string name) {
        ifstream file(folder+name);
        if (!file) throw runtime_error("Missing "+folder+name);
        return file;
    }
    void object() {
        auto file=input("base.obj");
        string line;
        bool visible=false;
        while(getline(file,line)){
            istringstream row(line);
            string op; row>>op;
            if(op=="v"){
                V v; row>>v.x>>v.y>>v.z; p.push_back(v);
            }else if(op=="g"){
                string group; row>>group; visible=group=="body";
            }else if(op=="f" && visible){
                Quad q;
                for(int &i:q){string field; row>>field; i=stoi(field)-1;}
                quads.push_back(q);
            }
        }
        if(quads.empty()||p.size()!=19158) throw runtime_error("Expected hm08");
    }
    void target(string name,double weight) {
        auto file=input("targets/"+name+".target");
        string line;
        while(getline(file,line)){
            if(line.empty()||line[0]=='#')continue;
            istringstream row(line); V d; int i;
            if(!(row>>i>>d.x>>d.y>>d.z))throw runtime_error(name);
            p.at(i)+=d*weight;
        }
    }
    // Read the two dictionaries of numeric arrays. No dependency on a
    // particular print width, line ordering, or the rest of the skeleton.
    void arrays(string fileName, string key, function<void(string,const vector<double>&)> visit){
        auto f=input(fileName);
        string data((istreambuf_iterator<char>(f)),{});
        auto start=data.find("\""+key+"\"");
        if(start==string::npos)throw runtime_error(fileName);
        size_t i=data.find('{',start)+1, end=data.find('}',i);
        while((i=data.find('"',i))<end){
            size_t j=data.find('"',i+1);
            string name=data.substr(i+1,j-i-1);
            i=data.find('[',j);
            vector<double> values;
            int depth=0;
            do {
                char c=data.at(i++);
                if(c=='[')++depth;
                else if(c==']')--depth;
                else if(isdigit(c)||c=='-'||c=='.'){
                    char *to;
                    values.push_back(strtod(data.c_str()+i-1,&to));
                    i=to-data.c_str();
                }
            }while(depth);
            visit(name,values);
        }
    }
    V joint(string bone,bool tail=false)const{return markers.at(bone+(tail?"____tail":"____head"));}
    Source(){
        object();
        target("asian-female-young",1);
        target("universal-female-young-averagemuscle-minweight",.20);
        target("female-young-averagemuscle-averageweight-idealproportions",.32);
        target("female-young-averagemuscle-averageweight-maxcup-maxfirmness",.46);
        arrays("default.mhskel","joints",[&](string name,const vector<double>& ids){
            V center; for(auto i:ids)center+=p.at(i);
            if(!ids.empty())markers[name]=center/double(ids.size());
        });
        influence.resize(p.size());
        arrays("default_weights.mhw","weights",[&](string name,const vector<double>& v){
            for(size_t i=0;i<v.size();i+=2)influence.at(v[i])[name]=v.at(i+1);
        });
    }
};
} // namespace atelier::body
