import sys
import os 


#NOTE: str -> fichier -> str -> dict -> tuple (arboré) -> list -> dict -> bytes | bytes-> tuple(arboré -grand,sans nombre) -> list -> bytes
#NOTE: quand on a \xff on de l'hexadécimal (1byte/octet = 2 hex)  et des lettres peuvent parfois être interprétées

#NOTE : opérateurs binaires : en fait, c'est plus simple de les utiliser que mod... comme on a des puiss de 2

class CompressionError(Exception) :
    """Abstract class for the compression's errors."""
    message : str =""
    def __init__(self, message :str):
        super().__init__(message)
        self.message = message
    def __str__(self) -> str:
        return ("CompressionError/devError :"+self.message)
class DecompressionError(Exception):
    """class for decompression errors."""
    message :str =""
    def __init__(self, message):
        super().__init__(message)
        self.message = message
    def __str__(self):
        return ("DecompressionError/devError :"+self.message)



def main() :
    length = len(sys.argv)
    if length < 2 :
        print("Nombre d'arguments insuffisant.")
        sys.exit()
    fichier = sys.argv[1]
    if not os.path.exists(fichier) :
        print("le fichier est non existant.")
        sys.exit()

    if fichier.endswith(".hlex"):
        mode = 2
    else : mode = 1
    fname = os.path.basename(fichier)

    if  mode == 1 and fname == (os.path.basename(sys.argv[0])) : #on utilise le fait que l'appel contient le fichier
        raise CompressionError("Le compresseur ne se compresse pas.")
    
    originData : str|bytes = getFile(fichier,mode)
    
    if mode == 1 :
        print("Compression choisie.\nEssai de la procédure de compression du fichier :"+fname)
        data,fname,smode = gestionCompress(originData,fname)
    else :
        print("décompression choisie.\nEssai de la procédure de décompression du fichier :"+fname)
        data,fname,smode = gestionDecomp(originData,fname)
    savingIn(data,fname,smode)
    return

def gestionCompress(text:str,fileName:str) -> tuple[str,bytes,str] :
    if not fileName.endswith(".txt") :
        print("Attention : compression d'un fichier non signalé comme texte.")
    ctexte = compression(text)
    return ctexte,(fileName+".hlex"),"bx"

def gestionDecomp(data:bytes,fileName:str) :
    if not fileName.endswith(".hlex") :
        print("\nATTENTION: decompression d'un fichier non enregistré comme compressé.")
        ans = input("Continuer ? (passer si oui sinon taper quelquechose) ")
        if ans.strip() :
            sys.exit(0)
    dtexte = decompression_TypeArbre(data)
    fileName = fileName.removesuffix(".hlex")
    if "(" in fileName : fileName = "".join(fileName.split("(")[:-1])
    return dtexte,fileName,"x"

def getFile(fileName:str, nmode:int)->str|bytes :
    try :
        if nmode == 1 :file = open(fileName,"r",encoding="utf-8")
        else :file = open(fileName,"rb") #il ne prend pas d'argument d'encodage
        data = file.read()
        file.close()
    except IOError as e :
        print("Une erreur d'ouverture a eu lieu.")
        print(e)
        sys.exit()
    except Exception as e :
        print("Un problème a eu lieu: "+type(e).__name__)
        sys.exit()
    return data


def savingIn (data :str|bytes ,fileName : str,smode :str, maxTries : int | None = 5) -> bool  :
    """Crée un nouveau fichier qui contient les données envoyées. <br> On rajoute <b>(n)</b> si le nom était déjà utilisé  """
    #TODO: s'il n'a pas d'extension ?
    opened = False
    error = ""
    tries = 1
    name :str = fileName 
    fname = ""
    while not (opened or error) and tries < maxTries :
        tries += 1
        try :
            file = open(name,smode)
            opened = True
        except FileExistsError:
            dname = fileName.split(".") # séparer de l'extension
            name = ".".join(dname[:-1]) + "("+ str(tries) + ")" +"." + dname[-1]   
        except Exception as e:
            error = type(e).__name__
        else :
            fname =os.path.basename(name)
            print("le fichier " + fname + " a été créé.")
    if error :
        print("La sauvegarde s'est mal passée. Erreur :"+ error)
    elif not (opened):
        print("Le nombre maximal d'essais de ",maxTries," est dépassé. Abandon de la sauvegarde.")
    if error or not opened :
        return False
    try :
        file.write(data)
        file.close()
    except Exception as e :
        print("La sauvegarde des données s'est mal passée : ",end="")
        print(type(e).__name__)
    else :
        print("la sauvegarde de "+fname+" s'est bien passé.")
        return True
    return False
def counterOcc(text:str) :
    """Count the frequency of a character in a string."""
    counter = {}
    while text :
        char = text[0]#pas besoin de déplacer l'lindex
        if not char in counter :
            counter[char] = text.count(char)
            text = text.replace(char,"")
    #est-ce plus efficace ?
    return counter

def inter_Count(d : dict[str,int])-> list[tuple[int,str]] :
    """interprète un dictionnaire en une liste de tuple de ses valeurs"""
    elist = []
    for k,i in d.items() :
        elist.append((i,k))#HACK: on a choisi de faire les données dans un sens : (int,str|tuple), pas le choix T~T
    return elist



def int_to_BList(number:int)->list[int]:#TESTÉ
    """obtenier une liste de 1 et 0 à partir de chiffre."""
    Blist = []
    while number > 0 :
        Blist.insert(0,number & 1) #opération binaire ! Aussi, on va pas le réarranger
        number = number >> 1
    return Blist

def intFrom_Blist(Blist:list,n = 8) :
    """obtenir un nombre d'une liste de binaire sans passer par la retransformation en bytes.
    ~"""
    number = 0
    n = min(n,len(Blist))
    for i in range(n) :
        number = number << 1|Blist[i]
    return number

def pumpTo_n(bList : list[int], n : int = 8) :
    """<h4>Change la taille d'une liste de bits en ajoutant des 0. </h4> <i>sans second arguments, rend une longueur de 8</i>"""
    l = len(bList)
    if l <= n : return ([0]*(n-l))+(bList)
    else : return bList[:n]

def int_to_OctBlist(number:int) :
    return pumpTo_n(int_to_BList(number))


def fusion_Poids(t1 : tuple[int,str | tuple],t2 : tuple[int,str|tuple])->tuple[int,tuple] :
    """Fusionne 2 braches pour former un tronc avec le poids total"""
    return ((t1[0]+t2[0]), (t1,t2) )

def inserIndex_Poids(t :tuple[int,str|tuple], arbre : list[tuple]) :
    i = 0
    al = len(arbre)
    while i < al and arbre[i][0] < t[0] :
        i+=1#on retire les 'append', en fait on ne crée pas d'autre liste
    return i
    



def fromPoundTo_Tree (itemList : list[tuple[int,tuple|str]]) :#FiXME: insert peut déranger et prendre du temps
    """<h4>Une version plus fonctionnelle et qui est malheureusement celle du prof.</h4>
    dépend de <i>inser_Poids</i> et <i>sorted</i>
    <br>lance 1 fois sorted et replace pour plus d'efficacité"""
    itemList = sorted(itemList,key=lambda item:item[0])#T~T
    itemNum = len(itemList)
    while itemNum > 1 :
        #prends les items les plus légers pour les fusionner
        c1 = itemList.pop(0)#plus court à écrire
        c2 = itemList.pop(0)
        couple = fusion_Poids(c1,c2)
        itemList.insert(inserIndex_Poids(couple, itemList),couple)# au lieu de sorted, le positionnement  est de n et pas nlogn sauf que INSERT
        itemNum -= 1
    return itemList[0]

def formatageD_Arbre_Blist(arbre :tuple)-> list :
    """Formatte les arbres(tuple) pour rendre leur forme sous forme linéarisée."""
    if not arbre :
        raise CompressionError("erreur de formattage : arbre non existant.")
    if not isinstance(arbre[1],tuple) :
        return [0]
    else :
        return [1]+ formatageD_Arbre_Blist(arbre[1][0]) + formatageD_Arbre_Blist(arbre[1][1])

def treeEnd_Index(Blist:list) -> int :#remplacer itemNumber par un compte de 0 dans la zone
    """maths, donne l'index du dernier élément de l'arbre binairelinéarisé"""
    noeuds,feuilles = 0,0
    lb = len(Blist)
    i = 0
    ended = 0
    while not ended and i < lb:
        if Blist[i] :noeuds += 1
        else :
            feuilles +=  1
            if feuilles == noeuds + 1: ended = i
        i += 1
    if not ended : ended = -1
    return ended
def getItemNumber_Blist(Blist:list) :
    """Sur la liste de booléens d'un arbre linéarisé, rend le nombre d'items contenus <br>valable uniquement pour les formats .hlex"""
    return Blist.count(0)
    




def getCharsFrom_Bytes(Blist : list,data:bytes,charsWanted:int)-> tuple[list[str],list[int],int] :
    """<h4>obtenir une liste des caractères boolléens de l'entête</h4>
    <br>supprime des éléments de la Blist initiale"""
    openedBytes = 0
    charList = []
    BlistLen = len(Blist)
    lenOfData  = len(data)
    charNumber = 0
    nbits = 8
    notLasted = True
    while  charNumber < charsWanted and notLasted :
        if nbits > BlistLen: #TODO: c'est le même que fromBlist_recupText
            if openedBytes >= lenOfData -1: #1 tour avant le bug
                notLasted = False
            Blist.extend(int_to_OctBlist(data[openedBytes]))
            openedBytes += 1
            BlistLen += 8 
        char = (charOf_Blist(Blist,nbits >> 3))
        if char is None :
            nbits += 8
        else :
            charList.append(char)
            del Blist[:(nbits)]#retire le caratère pris en compte
            BlistLen -= nbits
            nbits = 8
            charNumber += 1
    return charList,Blist, openedBytes
#TODO: créer une fonction qui va le gêrer pour les deux car il y a un paralélisme        
        



def fromBlistTo_Tree_Char(Blist : list,chars:list)-> tuple :
    """crée un arbre en utilisant la liste de l'arbre et la liste des caractères dans l'ordre.
    <br> permet l'encodage. Ne porte pas les poids."""
    if Blist[0] :
        if Blist[1] :
            i = treeEnd_Index(Blist[1:]) +1#adaptation à la liste actuelle
            return (0,((fromBlistTo_Tree_Char(Blist[1:(i+1)],chars)),(fromBlistTo_Tree_Char(Blist[(i+1):],chars))))
            # + 1 car non inclus
        elif Blist[2] :
            return (0,((0,chars.pop(0)),(fromBlistTo_Tree_Char(Blist[2:],chars))))
        else : return (0,((0,chars.pop(0)),(0,chars.pop(0))))
    else :
        return (0,chars.pop(0))
    

def codes(tree:tuple,b:tuple[int]|None=()) -> list[tuple[str,tuple[int]]] : #TESTÉ
    """<h4>décoder l'arbre binaire en codes pour chaque pointe"""
    n = 0
    r_c = []
    for sub in tree[1] :#(poids)(tuple|lettre)
        c = b +(n & 1,) #binaire !
        if isinstance(sub[1],tuple) :
            r_c += codes(sub,c)
        else :
            r_c += [(str(sub[1]),c)]
        n +=1
    return r_c  #NOTE: on change pour les tuple. plus économiques


def inter_Code(cList : list) ->dict[str,list] :#TESTÉ
    """<h4>retransformer la liste de codes en dictionnaires mais linéaire."""
    d = {}
    for char,code in cList :
        d[char] = code
    return d


def codeTo_string_R(tree:tuple[tuple,str],bCode:tuple)->str|None :#ToDO: il va falloir déterminer la longueur sans le lancer 1000 fois
    """<h4>retransformer d'un code à une variable par l'arborescence.</h4>
    renvoie <code>None</code> s'il n'y a pas de texte à ce niveau
    <br><i>il n'est techniquement pas possible de sortir de l'arbre sans croiser de feuilles."""
    lCode = len(bCode) 
    isChar = len(tree[1]) <= 1 #remplace isInstance
    if isChar :
        if lCode == 0 :
            return tree[1]
    if lCode == 0 or isChar: return None
    return codeTo_string_R(tree[1][bCode[0]],bCode[1:]) # (code),(tuple|valeur)

def parseTextTo_bytes(text : str, codeDict : dict,frequencies : dict,byte :int|None = 0,nBits : int |None = 8) ->tuple[bytes,int,int] :
    """<h4>Transformer un texte en bytes selon une codification donnée.</h4>
    Accepte les données de base pour l'écriture de bits, pour permettre de poursuivre une chaine.
    <br><b>le problème est qu'il écrit jusqu à la fin de l'octet, et ça corompt la sauvegarde.</b>
    <br>Il écrit aussi le nombre de Bits de décalage.
    <br>utilise encodeBList"""
    data = bytes()
    suite = []
    sl = 0
    #compte la longueur prévue
    #NOTE: on evite de surcharger la heap (tout décoder en même temps) et de faire "len" dessus.
    for k in frequencies.keys() :
        if not k in codeDict : raise CompressionError("les caractères ne sont pas les mêmes dans les codes et les occurences.")
        sl += frequencies[k]*len(codeDict[k])#déterminer la taille que ça prendra
        
    sl += 3
    offset = nBits-((sl) & 7) #sl-3 : décalage local 
    #NOTE: l'opérateur binaire fait le mod 8 soit %8
    if offset < 0 : offset +=8
    if offset == 8 : offset = 0
    suite = pumpTo_n(int_to_BList(offset),3)  
    #NOTE:mettre en entête, au début du texte le nombre de bits de décalage
    #NOTE: à ne pas changer en 'oct' car on met que 3 bits.
    max = getLMaxOfCode_D(codeDict)
    if max == 0 : raise CompressionError("les codes sont d'une longueur impossible de 0.")
    nmax = int(200/max)
    if not nmax : nmax = 1 #faut avancer quoi
    textLength = len(text)
    i = 0
    j = 0
    notLast_Turn = True
    while i < textLength or notLast_Turn : #ça doit pouvoir continuer le dernier cycle
        while j < textLength and j < i :
            suite += codeDict[text[j]]
            j+=1
        d,byte,nBits = encodeBList(suite,byte,nBits)
        data += d
        if i > textLength : notLast_Turn = False
        i += nmax
        del suite[:]
    #HACK:  EndData gèrera la corruption du texte.
    return data,byte,nBits

def fromBlist_recupText(tree : tuple,Blist :list[int], source : bytes)-> str :
    """<h4>Permet de trans former une entrée de bytes en texte en fonction d'un arbre de de lettres (codes ou poids)</h4>
    <i>il se peut parfois qu'il y ait des corruptions en rajout de textes à la fin.</i> <br>rend un type <code>str</code>
    <br> supprime des données de la Blist originelle."""
    text = ""
    allCodes = codes(tree)
    dataLen = len(source)
    stillRawData = dataLen > 0 #la selution
    sample = Blist
    sampleIndex = 0
    sampleLen = len(sample) #ne pas recalculer pour rien
    minLength :int = getLMinOfCode_L(allCodes)
    #maxLength = getLMaxOfCode_L(allCodes)
    codeLen = minLength 
    
    if sampleLen < 3 : #pas le choix
        if not dataLen : raise DecompressionError ("Données insuffisantes, au delà des entêtes")
        sample.extend(int_to_OctBlist(source[0]))#economiser ?
        sampleIndex = 1
        sampleLen += 8

    offset = intFrom_Blist(sample[:3])
    sampleLen -= 3+offset#essayer d'affecter jusqu'à la fin du
    del allCodes,sample[:3],offset
    
    #NOTE: la version antérieure disfonctionnait dans 1 unique cas : fichier court [ decompressed = 0, datalen = 0, codelen > samplelen]
    #solution : stillRawData = datalen > 0 au départ; si faux et codelen > samplelen , c'est la fin, pas le bug
    while stillRawData or codeLen <= sampleLen: #HACK: le 'break' me ferait trop mal 
        if codeLen > sampleLen :#si on a rien trouvé avec ce qu'il y a .
            if sampleIndex >= dataLen-1 :
                stillRawData = False 
            sample.extend(int_to_OctBlist(source[sampleIndex]))
            sampleIndex += 1
            sampleLen += 8#on prend 1 octet
        char = codeTo_string_R(tree,sample[:codeLen])#la récursivité serait plus efficace, car dichotomie
        if char is None :
            codeLen += 1
        else :
            text += char
            del sample[:codeLen] #semble plus efficace (ne reconstruit pas de liste)
            sampleLen -= codeLen
            codeLen = minLength
    return text





def encodeBList(Blist:list[int]|tuple[int],byte:int = 0,nBits:int = 8) -> tuple[bytes,int,int] : #TODO: à tester
    """<h4>fonction qui, seule peut permettre l'encodage d'une suite de bits avec les infos de base.</h4>
    je ne sais si ce serait le temps d'exécution qui le défavoriserait""" 
    data = bytes()
    length = len(Blist)
    cap = length
    FirstWriteIndex = 0    #nombre de d'octets qu'on utilise à l'arrivée, de l'espace restant
    if nBits <= length : 
        cap = nBits
        FirstWriteIndex = cap
    floor = 0

    while cap <= length :
        for b in Blist[floor:cap] : # list[inclus:exlus], si cap = lcode : pas de bug
            byte = (byte << 1) | b
        if (cap-floor == nBits): #NOTE: s'assurer qu'on a dépassé le nombre de bits à prendre
            data += byte.to_bytes()
            byte = 0
            nBits = 8
        floor = cap
        if (length) < (cap + 8) and cap != length : cap = length
        else : cap += 8        
    nBits -=(length-FirstWriteIndex) & 7 #3bits: %8 modulo 8 pour le nombre de cycles écoulés

    if not nBits :#retirable aux risques et périls
        nBits = 8
        data += byte.to_bytes()
        byte = 0
    return data, byte, nBits

def endData(data : bytes, byte : int, nBits : int) :
    if nBits == 8 : return data
    return data + (byte << nBits).to_bytes()

def encode_char(char : str,byte:int,nBits:int) -> tuple[bytes,int]:
    """<h4>methode d'encodage de caratères en bytes sur 8bits.</h4>
    <i>n'a pas besoin de rendre nBits car il ne change pas</i>"""
    data = bytes()
    if len(char) > 1 :
        raise CompressionError("Il faut un string d'une longueur maximale de 1 pou l'encodage de caractères.")
    c = char.encode("utf-8") #encode le caractère
    Blist = []
    for i in range(len(c)) :
        Blist += int_to_OctBlist(c[i])
    #remmettre en Blist
    data,byte,nBits = encodeBList(Blist,byte,nBits)
    #en temps normal le nbits est le même
    return data,byte

def charOf_Blist(Blist : list, n=1)-> str:
    """decode une lettre à partir de Blistes. utilise <i>Int_ofBlist</i>
    <br>Avec le nombre d'octets à prendre en compte"""
    octet = bytes()
   
    for i in range(0,n) :
        octet += intFrom_Blist(Blist[(i << 3):(i << 3)+8]).to_bytes()# bitwise PARTOUT !
    try : char = octet.decode()
    except UnicodeDecodeError : 
        char = None
    except Exception as e :
        print("une erreur inatendue est survenue : "+type(e).__name__)
        sys.exit()
    return char 



def getLMaxOfCode_D(codeDict : dict[str,tuple])->int :
    """<h4>Obtenier la longueur maximale d'un code dans un <b>Dictionnaire</b>."""
    return len(max(codeDict.values(),key=lambda item:len(item)))

def getLMaxOfCode_L(codeList : list[tuple[int,str]])->int :
    """<h4>La longueur maximale des codes dans une <b>liste.</h4> """
    return len(max(codeList,key=lambda item:len(item[0])))

def getLMinOfCode_D(codeDict: dict[str,tuple]) -> int : #HACK: pour la décompression, on peut les ranger par taille, mais l'arbre est mieux
    """<h4>La longueur minimale les codes dans un <b>dictionnaire."""
    return len(min(codeDict.values(),key=lambda item:len(item)))#Fonctionne T_T 

def getLMinOfCode_L(codeList : list[tuple,str]) -> int :
    """<h4>La longueur minimale des codes d'une <b>liste de tuple</b>. """
    return len(min(codeList,key=lambda item:len(item[1]))[1])




def entêteTo_bytes(arbre : tuple,cDict : dict[str,tuple])-> tuple[bytes,int,int] :
    """Créee une entête de fichier à paartir de l'arbre des poids sous forme binaire.
    ~
    permet en encodage plus simple des codes. <i>Utilise encodeBlist & encode_char.</i>"""
    byte = 0
    wbytes = bytes()
    nbits = 8
    arbreData = formatageD_Arbre_Blist(arbre)
    
    #print(arbre,cDict)
    #print(arbreData)

    entête,byte,nbits =encodeBList(arbreData)
    
    #FIXME : return back after
    for k in cDict.keys() :
        wbytes,byte = encode_char(k,byte,nbits)
        entête += wbytes
        wbytes = bytes()
    return entête, byte,nbits




def compression(text : str) -> bytes :
    occurences = counterOcc(text)
    arbre = fromPoundTo_Tree(inter_Count(occurences))
    cDict = inter_Code(codes(arbre))
    data = bytes()
    d,tb,tn = entêteTo_bytes(arbre,cDict)#transfer bytes, transfer nBits 
    data += d
    d = bytes()#réinitialise pour les tests.
    d,tb,tn = parseTextTo_bytes(text,cDict,occurences,tb,tn)
    data += d
    d = bytes()#réinitialise
    data = endData(data,tb,tn)
    return data    

def decompression_TypeArbre(data : bytes)-> str:
    tEI = -1
    dataIndex = 0
    dl = len(data)
    BlistUnpack = []
    while tEI == -1 and dataIndex < dl:
        BlistUnpack.extend(int_to_OctBlist(data[dataIndex]))
        tEI = treeEnd_Index(BlistUnpack)
        dataIndex+=1
    
    if dataIndex == dl :
        raise DecompressionError("Format non reconnu lors de la formation de l'arbre.")
    treeBList = BlistUnpack[:tEI+1]
    
    del BlistUnpack[:tEI+1],dl
    cn = getItemNumber_Blist(treeBList)
    
    chars,sBlist, ob = getCharsFrom_Bytes(BlistUnpack,data[dataIndex:],cn)
    tree = fromBlistTo_Tree_Char(treeBList,chars)

    dataIndex += ob
    BlistUnpack = sBlist
    del treeBList,chars,tEI
    #print(codeTo_string_R(tree,[0])) Fonctionnel
    text = fromBlist_recupText(tree,BlistUnpack,data[dataIndex:])
    return text

main()
