	// Bespin Nights: one builder per newly created character.
	{
		SceneObject* pack = playerCreature->getSlottedObject("inventory");
		const String builderPath = "object/tangible/terminal/terminal_character_builder.iff";
		if (pack == nullptr) {
			error("Bespin Nights: no starter inventory");
			playerCreature->destroyPlayerCreatureFromDatabase(true);
			return false;
		}

		ManagedReference<SceneObject*> builder = zoneServer.get()->createObject(builderPath.hashCode(), 1);
		if (builder == nullptr || !pack->transferObject(builder, -1, false)) {
			if (builder != nullptr)
				builder->destroyObjectFromDatabase(true);
			error("Bespin Nights: starter Blue Frog grant failed");
			playerCreature->destroyPlayerCreatureFromDatabase(true);
			return false;
		}
	}
