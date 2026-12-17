// Exercise the grant's control flow without any game files.
#include <cassert>
#include <string>
struct String : std::string {
    using std::string::string;
    int hashCode() const { return 1; }
};
template<class T> using ManagedReference = T;
struct SceneObject {
    bool accept = true, deleted = false;
    int grants = 0;
    bool transferObject(SceneObject*, int slot, bool) {
        assert(slot == -1);
        if (accept) ++grants;
        return accept;
    }
    void destroyObjectFromDatabase(bool) { deleted = true; }
};
struct Character {
    SceneObject* bag;
    bool discarded = false;
    SceneObject* getSlottedObject(std::string slot) { assert(slot=="inventory"); return bag; }
    void destroyPlayerCreatureFromDatabase(bool) { discarded = true; }
};
struct Zone {
    SceneObject* item;
    Zone* get() { return this; }
    SceneObject* createObject(int, int persistence) { assert(persistence == 1); return item; }
};
void error(const char*) {}
bool grant(Character* playerCreature, Zone zoneServer) {
#include "bluefrog.inc"
    return true;
}
int main() {
    SceneObject pack, item;
    Character fresh{&pack}, missing{nullptr}, failed{&pack}, full{&pack};
    assert(grant(&fresh,{&item}) && pack.grants==1 && !item.deleted);
    assert(!grant(&missing,{&item}) && missing.discarded);
    assert(!grant(&failed,{nullptr}) && failed.discarded);
    pack.accept = false;
    assert(!grant(&full,{&item}) && full.discarded && item.deleted && pack.grants==1);
}
