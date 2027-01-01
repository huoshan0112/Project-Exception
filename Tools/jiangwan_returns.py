"""Return walls visible from the freight yard and from the riverside.
Built by ice_room.py for both LODs of StudioStreet. Dimensions in metres.
"""


def cloth_workroom(x, box, bar):
    """The south front belongs to the cloth shop. Its return faces east.
    Move the upper wall back 60 cm to leave real shade in the ironing gallery.
    The pedestrian lane below keeps its old edge at 15.353.
    """
    box(x, 9.27, 1.96, 4.542, 4.5, 3.92, 'Tile')
    box(x-.30, 9.27, 8.416, 3.942, 4.5, 8.992, 'Paint')
    # Retain the original corners behind the street-facing gallery.
    box(15.036, 7.194, 8.416, .627, .348, 8.992, 'Paint')
    box(15.036, 11.359, 8.416, .627, .322, 8.992, 'Lime')
    box(15.301, 11.306, 6.488, .169, .398, 12.97, 'Tile')
    box(15.365, 9.295, .244, .087, 4.42, .488, 'Dark')
    # Ground-floor delivery leaves and a high fanlight at the stitching table.
    box(15.375, 8.087, 1.496, .07, 1.626, 2.987, 'Dark')
    box(15.423, 8.087, 1.181, .049, 1.479, 2.31, 'Cotton')
    box(15.462, 8.087, 1.178, .063, .053, 2.338, 'Jade')
    box(15.402, 10.027, 2.231, .119, 1.71, 1.317, 'Ink')
    box(15.488, 10.027, 1.539, .328, 1.87, .123, 'Lime')
    for y in (9.201,9.716,10.302,10.865):
        box(15.475, y, 2.235, .058, .053, 1.309, 'Jade')
    for h in (2.545,2.831):
        box(15.473,10.026,h,.067,1.748,.047,'Jade')
    for y in (7.609,8.099,8.583):
        box(15.425,y,2.635,.063,.412,.423,'Ink')
    for h in (.219,1.061,2.127):
        box(15.464,8.085,h,.052,1.473,.071,'Jade')
    for y in (7.983,8.189):
        bar((15.501,y,.896),(15.501,y,1.232),.018,'Chrome',6)
    # Raised shutters let light in on two levels. Third floor was enclosed.
    for j in range(3):
        z = 5.42+j*2.85
        floor = z-1.207
        box(15.185,9.282,floor,1.032,4.347,.163,'Lime')
        box(15.624,9.294,floor-.101,.122,4.381,.082,'Jade')
        for k,y in enumerate((7.979,9.218,10.431)):
            box(14.788,y,z,.105,1.129,1.998,'Dark')
            box(14.855,y,z+.036,.043,1.021,1.763,
                'WarmPane' if (k,j) in ((0,0),(2,1)) else 'Ink')
            box(14.899,y,z+.015,.059,.058,1.812,'Jade')
            box(14.896,y,z+.57,.059,1.059,.063,'Jade')
        for y in (7.426,8.593,9.827,11.068):
            box(15.44,y,z+.164,.095,.084,2.774,'Dark')
        if j==2:
            box(15.391,9.256,z-.873,.095,3.673,.607,'Tile')
            for t in range(7):
                y=7.717+.519*t
                box(15.415,y,z+.332,.048,.474,1.691,'Ink' if t!=3 else 'WarmPane')
                box(15.485,y-.251,z+.361,.053,.042,1.781,'Chrome')
            box(15.478,9.26,z+.848,.08,3.727,.062,'Chrome')
        else:
            box(15.574,9.253,z-.185,.073,3.777,.071,'Jade')
            box(15.571,9.253,z-.938,.066,3.721,.052,'Jade')
            for k in range(15):
                box(15.574,7.501+.25*k,z-.608,.034,.038,.986,'Jade')
            for k in range(2):
                y=7.963+1.216*(j+k)
                height=(1.08,.54,.795,1.384)[j*2+k]
                box(15.468,y,z+1.49-height*.5,.041,1.097,height,'Canvas')
                bar((15.466,y-.55,z+1.49-height),(15.466,y+.55,z+1.49-height),.043,'Cotton',6)
                # Keep both ties at either distance. They set the roof-side
                # bound of Frontage_Cotton as well as holding up the blind.
                for u in (y-.43,y+.43):
                    box(15.497,u,z+1.49-height*.5,.027,.018,height,'Cotton')
    # A roof laundry runs back from the outer edge, beside the stair head.
    box(15.447,9.26,12.692,.181,3.792,.284,'Jade')
    box(x,9.257,12.926,4.887,4.761,.229,'Lime')
    box(x-.832,9.962,14.109,2.693,2.988,2.341,'Lime')
    box(x-.832,9.962,15.336,2.974,3.284,.155,'Paint')
    box(13.62,9.841,14.16,.046,1.803,.854,'Dark')
    for j in range(4):
        box(13.658,9.841,13.862+j*.185,.097,1.741,.074,'Jade')
    for y in (7.104,9.259,11.38):
        box(15.216,y,13.526,.164,.167,1.076,'Paint')
    for h in (13.245,13.603,13.994):
        box(15.211,9.247,h,.074,4.31,.067,'Jade')
        box(x,7.139,h,4.306,.077,.064,'Jade')
    # All trim on the walkable level lies west of the player's shoulder.
    bar((15.465,11.225,.197),(15.465,11.225,12.853),.056,'Jade',7)
    for y in (7.436,11.065):
        bar((14.884,y,12.887),(15.59,y,12.887),.047,'Dark',6)


def river_backs(j, x, h, box, plane):
    """North returns of the actual blocks in the street file, not new lots.
    Large panes and solid shade lips read at 35-55 m. No thin balcony rods.
    """
    style = j % 3
    n = int((h-4.1)/2.69)
    for k in range(n+1):
        z=4.39+k*2.69
        if z+.918 > h:
            break
        if style==1:
            # An open concrete stair, paired half-storey landings.
            for t in (-1,1):
                u=x+.502+t*.877
                base=z+.484*t
                plane(u,4.052,base,1.51,1.582,'Ink')
                plane(u-.159,4.07,base,.13,1.584,'Dark')
                box(u,4.201,base-.768,1.65,.416,.174,'Lime')
                plane(u,4.399,base-.422,1.57,.604,'Jade')
            plane(x-1.722,4.054,z+.216,.671,1.69,'Dark')
        elif style==2:
            # Rear kitchen balconies against a stripe of green mosaic.
            plane(x,4.052,z,3.93,1.806,'Ink')
            if k%2:
                plane(x-.989,4.071,z+.403,1.091,.778,'WarmPane')
            if k==2:
                box(x+.652,4.702,z+.134,1.104,.218,.576,'Paint')
            box(x,4.313,z-.949,4.37,.662,.132,'Lime')
            box(x,4.592,z-.607,4.018,.144,.631,'Tile' if k!=1 else 'Paint')
            for offset in (-1.988,-.389,1.99):
                box(x+offset,4.317,z+.27,.136,.611,2.063,'Dark')
        else:
            for t in (-1,1):
                u=x+t*.992
                plane(u,4.052,z,1.464,1.614,'WarmPane' if k==2 and t>0 else 'Ink')
                box(u,4.17,z+.896,1.78,.309,.173,'Paint')
    if style==1:
        box(x-1.693,4.185,h*.5,.205,.354,h,'Lime')
        box(x+.562,4.153,h-1.174,3.71,.334,.157,'Lime')
    elif style==2:
        box(x+.514,2.581,h+.843,2.823,2.514,1.729,'Lime')
        box(x+.514,2.625,h+1.734,3.074,2.82,.173,'Dark')
        plane(x+.514,3.876,h+.87,1.351,.621,'Ink')
    box(x,1.098,h,4.877,6.336,.22,'Paint' if style!=1 else 'Lime')


def north_lights(x, y, h, box, plane, roundel):
    """The tall office wing behind the row has its own high light bands."""
    for k in range(5):
        z=h-1.946-k*3
        if z<11:
            break
        for t in (-1,1):
            centre=x+t*1.825
            plane(centre,y+3.016,z,3.36,1.691,'Ink')
            for off in (-.556,.556):
                plane(centre+off,y+3.053,z,.126,1.706,'Dark')
            if (k,t) in ((0,1),(1,-1),(2,-1),(2,1)):
                plane(centre+t*1.086,y+3.031,z+.059,1.014,1.554,'WarmPane')
        box(x,y+3.163,z-.927,7.41,.491,.233,'Lime')
    for a in (-3.582,0,3.582):
        box(x+a,y+3.133,h-6.39,.179,.42,12.644,'Lime')
    # The far roof is seen almost edge-on. A header tank sits on a short
    # four-leg frame next to the existing stair head, with a return pipe.
    for dx in (-.718,.718):
        for dy in (-.603,.603):
            box(x+1.746+dx,y+1.371+dy,h+.646,.162,.166,1.078,'Dark')
    box(x+1.746,y+1.371,h+1.137,2.261,2.181,.217,'Paint')
    roundel(x+1.746,y+1.371,h+2.091,1.036,1.698,'Jade',n=12)
    for level in (1.344,2.081,2.856):
        roundel(x+1.746,y+1.371,h+level,1.078,.114,'Dark',n=12)
    roundel(x+1.746,y+1.371,h+3.012,1.084,.174,'Lime',.709,n=12)
    box(x+.52,y+1.34,h+1.35,.175,.164,2.514,'Dark')
    box(x+.683,y+1.34,h+2.53,.405,.166,.159,'Dark')
