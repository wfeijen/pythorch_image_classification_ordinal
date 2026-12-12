# Leest de images uit:
#  /home/willem/Data_neurale_netwerken/classificatie_arbitrair_onderscheid/ontwikkel/gedownload
# Bepaalt een nieuwe naam met behulp van bighaPast de naam van images en bijbehorende xmp files.
# De xmp files hebben dezelfde naam als de image, maar met de extensie .xmp.
# Vervolgens worde images verplaatst naar:
#  /home/willem/Data_neurale_netwerken/classificatie_arbitrair_onderscheid/ontwikkel/bron
# Om te voorkomen dat de directory te groodt wordt worden de images in subdirectories geplaatst op
# basis van de eerste 2 letters van de hash. De directories daaronder worden van subdirectories voorzien
# op basis van de volgende 2 letters van de hash. De images worden in de subsubdirectory geplaatst.
# vooraf wordt telkens gecontroleerd of er al een image met dezelfde hash bestaat.
# Zo ja, dan worden de image en de xmp file niet verplaatst.

import imagehash

def HashPicture(img):
    try:
        return str(imagehash.phash(img, hash_size=16))
    except OSError as err:
        print('probleem met big hashen: ', err)
        return ''