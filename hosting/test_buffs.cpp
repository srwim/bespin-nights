#include <cassert>
#include <string>
#include <map>
#include <memory>
#include <vector>

struct String:std::string {
    using std::string::string;
    unsigned hashCode() const { assert(*this=="squadleader"); return 99; }
};
template<typename T> using ManagedReference=T;
struct Player;
enum class BuffType { MEDICAL, PERFORMANCE, SKILL };
struct Buff {
    unsigned id;
    int time;
    BuffType kind;
    std::map<int,int> stats;
    std::map<std::string,int> mods;
    Buff(Player*,unsigned key,int ttl,BuffType t):id(key),time(ttl),kind(t){}
    int getAttributeModifierValue(int k){return stats.at(k);}
    void setAttributeModifier(int k,int v){stats[k]=v;}
    void setSkillModifier(std::string k,int v){mods[k]=v;}
    int getTimeLeft(){return time;}
    void renew(int ttl){time=ttl;}
    void sendTo(Player*){}
};
struct Locker { explicit Locker(Buff*){} };
struct Player {
    bool grouped=false;
    std::map<unsigned,std::unique_ptr<Buff>> effects;
    Player* getGroup(){return grouped?this:nullptr;}
    bool hasBuff(unsigned id){return effects.count(id);}
    Buff* getBuff(unsigned id){return hasBuff(id)?effects.at(id).get():nullptr;}
    void removeBuff(unsigned id){effects.erase(id);}
    void removeBuff(Buff* b){removeBuff(b->id);}
    void addBuff(Buff* b){assert(!hasBuff(b->id));effects[b->id].reset(b);}
    void sendSystemMessage(const char*){}
    void updateSpeedAndAccelerationMods(){}
};
#define BN_EFFECT_IDS 0,1,2,3,4,5,6,7,8
void selectBuff(Player* player,const std::string& templatePath){
    if(false){
#include "buffs.inc"
    }
}
int main(){
    Player p;
    selectBuff(&p,"bn_doctor");
    assert(p.effects.size()==6);
    for(int i=0;i<6;i++){
        auto b=p.getBuff(i);
        assert(b->kind==BuffType::MEDICAL && b->stats.at(i)==2800 && b->time==28800);
    }
    p.getBuff(0)->stats[0]=3100;
    p.getBuff(1)->time=5;
    p.getBuff(2)->stats[2]=1200;
    p.getBuff(3)->time=60000;
    p.removeBuff(4u);
    selectBuff(&p,"bn_doctor");
    assert(p.getBuff(0)->stats.at(0)==3100 && p.getBuff(1)->time==28800);
    assert(p.getBuff(2)->stats.at(2)==2800 && p.getBuff(3)->time==60000 && p.hasBuff(4));
    selectBuff(&p,"bn_music");
    assert(!p.hasBuff(6) && p.hasBuff(7) && p.hasBuff(8));
    selectBuff(&p,"bn_dance");
    assert(p.getBuff(6)->stats.at(6)==1100);
    Player solo;
    selectBuff(&solo,"bn_all");
    selectBuff(&solo,"bn_all");
    assert(solo.effects.size()==10 && solo.getBuff(99)->mods.size()==4);
    Player grouped;
    grouped.grouped=true;
    selectBuff(&grouped,"bn_all");
    assert(grouped.effects.size()==9 && !grouped.hasBuff(99));
    grouped.addBuff(new Buff(&grouped,99,300,BuffType::SKILL));
    selectBuff(&grouped,"bn_squad");
    assert(grouped.getBuff(99)->time==300);
}
