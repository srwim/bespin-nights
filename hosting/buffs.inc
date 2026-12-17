			} else if (templatePath == "bn_all" || templatePath == "bn_doctor" ||
					templatePath == "bn_dance" || templatePath == "bn_music" || templatePath == "bn_squad") {
				const bool all = templatePath == "bn_all";
				const bool solo = player->getGroup() == nullptr;
				const int seconds = 8 * 3600;
				const int doctor = 2800;
				const int entertainer = 1100;
				const unsigned int ids[] = { BN_EFFECT_IDS };

				for (int stat = 0; stat < 9; ++stat) {
					const bool medical = stat < 6;
					if (!all && !(medical && templatePath == "bn_doctor") &&
							!(stat == 6 && templatePath == "bn_dance") &&
							!(stat >= 7 && templatePath == "bn_music"))
						continue;
					const int amount = medical ? doctor : entertainer;
					ManagedReference<Buff*> current = player->getBuff(ids[stat]);
					if (current != nullptr) {
						Locker guard(current);
						const int active = current->getAttributeModifierValue(stat);
						if (active > amount)
							continue;
						if (active == amount) {
							if (current->getTimeLeft() < seconds) {
								current->renew(seconds);
								current->sendTo(player);
							}
							continue;
						}
						player->removeBuff(current);
					}
					ManagedReference<Buff*> next = new Buff(player, ids[stat], seconds,
						medical ? BuffType::MEDICAL : BuffType::PERFORMANCE);
					Locker guard(next);
					next->setAttributeModifier(stat, amount);
					player->addBuff(next);
				}

				if (all || templatePath == "bn_squad") {
					if (solo) {
						const String key = "squadleader";
						const auto id = key.hashCode();
						if (player->hasBuff(id))
							player->removeBuff(id);
						ManagedReference<Buff*> bonus = new Buff(player, id, seconds, BuffType::SKILL);
						Locker guard(bonus);
						bonus->setSkillModifier("slope_move", 15);
						bonus->setSkillModifier("burst_run", 15);
						bonus->setSkillModifier("private_group_ranged_defense", 10);
						bonus->setSkillModifier("private_group_melee_defense", 10);
						player->addBuff(bonus);
						player->updateSpeedAndAccelerationMods();
					} else {
						player->sendSystemMessage("Squad Leader bonus skipped while grouped.");
					}
				}
				if (solo || templatePath != "bn_squad")
					player->sendSystemMessage("Free buffs applied. Stronger attribute bonuses kept.");
