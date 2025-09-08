from lxml import etree as ET
from lxml.builder import ElementMaker, E

from PIL import Image
from PIL.ExifTags import TAGS

######## WARNING : dans ce cas présent, celui du Vieux Hué, exécuter ce script EN PREMIER ########

def main():

    # Fichier à diviser
    bigalto = "vieuxhue_alto.xml"
        
    # Parser et namespaces
    xml_parser = ET.XMLParser(remove_blank_text=True)
    tree = ET.parse(bigalto, xml_parser)
    initalto = tree.getroot()

    xsi = 'http://www.w3.org/2001/XMLSchema-instance'
    xmlns = 'http://www.loc.gov/standards/alto/ns-v4#'
    xlink = 'http://www.w3.org/1999/xlink'
    schemaLocation = 'http://www.loc.gov/standards/alto/ns-v4# http://www.loc.gov/standards/alto/v4/alto-4-3.xsd'
    nsmap={'xmlns':xmlns, 'xmlns:xlink':xlink, 'xmlns:xsi':xsi, 'xsi:schemaLocation':schemaLocation, 'None':xmlns}
    nsmap = {k:v for k, v in initalto.nsmap.items()}
    
    # Appel fonction de création d'un fichier pour chaque page
    pages = initalto.findall("./Layout/Page", nsmap)
    for page in pages:
        newalto = create_newalto(page, nsmap)
    print("Nouveaux fichiers alto générés.")
    
    
def create_newalto(page, nsmap):

    # Créer nouvel élément racine avec namespaces
    xsi = 'http://www.w3.org/2001/XMLSchema-instance'
    E = ElementMaker(nsmap={'xsi':xsi, None:'http://www.loc.gov/standards/alto/ns-v4#'})																									
    newalto = E.alto()
    newalto.attrib['{{{pre}}}schemaLocation'.format(pre=xsi)] = 'http://www.loc.gov/standards/alto/ns-v4# http://www.loc.gov/standards/alto/v4/alto-4-3.xsd'  
        
    ## Bloc 1 : <Description>
    description = ET.SubElement(newalto, "Description")
    measurementUnit = ET.SubElement(description, "MeasurementUnit")
    measurementUnit.text = "pixel"
    sourceImageInformation = ET.SubElement(description, "sourceImageInformation")
    imagename = ET.SubElement(sourceImageInformation, "fileName")
    image_number = page.get('PHYSICAL_IMG_NR')
    # Ajuster le nom de fichier pour qu'il soit le même que celui de l'image correspondante
    if len(image_number) == 1:
        image_number = '000' + image_number
    else:
        image_number = '00' + image_number    
    filename = "BULAC_PER_8_11256_1928_02_" + image_number
    imagename.text = filename + ".jpg"
        
    ## Bloc 2 : <Tags>
    tags = ET.SubElement(newalto, "Tags")
    tag1 = ET.SubElement(tags, "OtherTag")
    tag1.set("ID", "TYPE_1")
    tag1.set("LABEL", "line")
    tag2 = ET.SubElement(tags, "OtherTag")
    tag2.set("ID", "TYPE_2")
    tag2.set("LABEL", "text")
        
    ## Bloc 3 : <Layout>
    layout = ET.SubElement(newalto, "Layout")
    
    # <Page>
    newpage = ET.SubElement(layout, "Page")
    for att, val in page.attrib.items():
        newpage.set(att, val)
    
    # <PrintSpace>
    initprintspace = page.find("./PrintSpace", nsmap)
    newprintspace = ET.SubElement(newpage, "PrintSpace")
    for att, val in initprintspace.attrib.items():
        newprintspace.set(att, val)
        
    # <TextBlock>
    textblocks = initprintspace.findall("./ComposedBlock/TextBlock", nsmap)
    for block in textblocks:
        textblock = ET.SubElement(newprintspace, "TextBlock")
        for att, val in block.attrib.items():
            textblock.set(att, val)
        
        # <TextLine>
        textlines = block.findall("./TextLine", nsmap)
        for line in textlines:
            textline = ET.SubElement(textblock, "TextLine")
            for att, val in line.attrib.items():
                textline.set(att, val)
                
            # <String> & <SP>
            # Grand problème: ces éléments doivent être ajoutés par alternance. 
            # Or parfois il n'y a pas autant de <String> que de <SP> ; heureusement, la différence n'est que de 1
            strings = line.findall("./String", nsmap)
            spaces = line.findall("./SP", nsmap)
            range_min = min(len(strings), len(spaces))
            
            for i in range(range_min):
                string = ET.SubElement(textline, "String")
                for att, val in strings[i].attrib.items():
                    string.set(att, val)
                space = ET.SubElement(textline, "SP")
                for att, val in spaces[i].attrib.items():
                    space.set(att, val)                 
            if len(strings) > len(spaces):
                string = ET.SubElement(textline, "String")
                for att, val in strings[-1].attrib.items():
                    string.set(att, val)
            if len(spaces) > len(strings):
                space = ET.SubElement(textline, "SP")
                for att, val in spaces[-1].attrib.items():
                    space.set(att, val)       

    newaltofile = save_as_file(newalto, filename)

    return newaltofile
  
    
def save_as_file(newalto, filename):
    filename = filename + '.xml'
    with open('alto_post_split/' + filename, "w", encoding="utf-8") as f:
        f.write(ET.tostring(newalto, pretty_print=True, encoding="utf-8", xml_declaration=True).decode('utf-8'))

main()
