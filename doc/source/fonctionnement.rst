Fonctionnement
==============

Le juste prix
-------------

Le modèle est une forêt aléatoire (scikit-learn). Il apprend sur des annonces
le lien entre la marque, le modèle, le carburant, l'année, le kilométrage et le
prix.

Pour mesurer sa qualité, il apprend sur 80 % des annonces et il est noté sur
les 20 % restants. Sur les annonces simulées, l'erreur moyenne est d'environ
750 euros. Ce score serait sûrement moins bon sur de vraies annonces.

Le verdict
----------

Le verdict dépend de l'écart entre le prix demandé et le juste prix :

.. math::

   \text{écart} = \frac{\text{prix demandé} - \text{juste prix}}{\text{juste prix}} \times 100

==========================================  ==================
Écart                                       Verdict
==========================================  ==================
-30 % ou moins                              Offre suspecte
entre -30 % et -15 %                        Excellente affaire
entre -15 % et -5 %                         Bonne affaire
entre -5 % et +5 %                          Prix correct
plus de +5 %                                Trop cher
==========================================  ==================

Ces seuils sont un choix du projet, pas une règle officielle.

La carte grise
--------------

Le prix est le nombre de chevaux fiscaux multiplié par le tarif de la région,
plus 11 euros de taxe fixe et 2,76 euros d'envoi. La partie régionale est
divisée par deux pour une voiture de 10 ans ou plus.

Le coût réel
------------

.. math::

   \text{coût} = \text{achat} + \text{carte grise} + \text{énergie}
   + \text{entretien} - \text{revente}

La voiture perd 9 % de sa valeur chaque année : c'est une hypothèse.
L'assurance et les réparations imprévues ne sont pas comptées.
