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


def street_approach(side,box,roundel,section):
    """Recess the two existing apartment ends above/beyond the bus road.
    All dimensions are from the original six-metre carriageway. This is
    the distant street shell only. There is no new playable interior.
    """
    from math import sin,cos,pi
    if side<0:
        # A brick transfer arch, a cream archivolt and a shallow upper
        # gallery. The soffit spans the street instead of a painted void.
        for s in (-1,1):
            y=-11+4.733*s
            box(-37.74,y,3.672,5.802,1.74,7.97,'Rose')
            box(-37.62,y,2.05,6.26,1.916,4.544,'Lime')
            box(-37.66,y,4.309,6.517,2.022,.324,'Paint')
            box(-34.692,y,2.157,.386,.898,3.982,'Tile')
            box(-34.483,y,2.435,.084,.413,2.153,'Dark')
        def line(i,dr,top=False):
            a=i*pi/18
            return (-11-(3.89+dr)*cos(a),7.618 if top else 4.34+(2.39+dr)*sin(a))
        for i in range(18):
            section(-40.629,-34.86,[line(i,0),line(i+1,0),line(i+1,0,True),line(i,0,True)],'Rose')
            for r,w,x,m in ((0,.306,-34.63,'Paint'),(.306,.085,-34.587,'Lime')):
                section(-34.89,x,[line(i,r),line(i+1,r),line(i+1,r+w),line(i,r+w)],m)
        box(-34.546,-11,6.974,.461,.703,.893,'Lime')
        box(-37.86,-11,9.623,5.976,11.31,4.16,'Rose')
        box(-37.67,-11,7.639,6.766,11.637,.374,'Paint')
        for i in range(7):
            y=-11+(i-3)*1.445
            box(-34.806,y,9.531,.225,1.227,2.561,'Ink' if i not in (0,5) else 'WarmPane')
            box(-34.65,y,10.172,.152,1.229,.136,'Dark')
            box(-34.664,y,9.524,.23,.082,2.623,'Dark')
            box(-34.41,y,8.581,.107,1.41,.537,'Jade')
        for i in range(8):
            box(-34.571,-11+(i-3.5)*1.445,9.545,.539,.172,3.675,'Paint')
        for z,w in ((11.416,11.628),(11.856,11.409),(12.112,7.982),(12.496,4.511)):
            box(-37.617,-11,z,6.599,w,.45,'Paint' if z<12 else 'Rose')
        for s in (-1,1):
            box(-37.51,-11+s*3.862,3.916,4.86,.197,.181,'Tile')
        # Through the portal the eye meets a sunlit cross-street.
        box(-54,-11,4.56,1.875,14.207,9.889,'Tile')
        for z in (1.548,4.681,7.616):
            for j in range(5):
                box(-52.911,-11+(j-2)*2.565,z,.376,1.79,1.929 if z>3 else 2.95,'Ink' if z>3 else 'Shutter')
            box(-52.86,-11,z+1.354,1.06,14.253,.285,'Paint')
        return
    # Rounded eastern corner. The narrow apartment wing turns its back
    # wall out of the road and carries a deep, striped concrete sunshade.
    box(50.799,-11,6.476,3.963,15.289,13.611,'Tile')
    for k in range(4):
        z=1.609+3.027*k
        for j in range(6):
            y=-11+(j-2.5)*2.267
            box(48.697,y,z,.31,2.089,2.966 if not k else 1.717,'Shutter' if not k else 'Ink')
            if k:box(48.538,y,z,.092,.103,1.816,'Paint')
        box(48.609,-11,z+1.384,.968,14.516,.307,'Lime')
    # Keep the view open towards the river side of the bend. No low
    # soffit, opaque extension, or billboard may close the right lane.
    cx,cy=36.094,-4.764
    roundel(cx,cy,4.302,2.936,9.066,'Tile',n=24)
    for k in range(3):
        z=1.657+2.926*k
        roundel(cx,cy,z,2.984,2.51 if not k else 1.871,'Ink',n=24)
        for i in range(17):
            a=pi*.5+i*pi/12
            box(cx+2.998*cos(a),cy+2.998*sin(a),z,.169,.144,2.547,'Paint',a)
        roundel(cx,cy,z+1.326,3.481,.292,'Paint',n=24)
        roundel(cx,cy,z+1.172,3.461,.121,'Jade',n=24)
    for j in range(3):
        box(cx-2.839,cy,9.132+j*.358,.291,4.153-j*.743,.418,'Paint')
    # Link the drum to the stair tower at its rear. The old painted
    # concrete lattice shades the upper landing, visible over the tea shop.
    box(cx,cy,8.974,5.938,1.211,.494,'Jade')
    box(35.162,-3.958,13.369,4.238,1.386,8.676,'Lime')
    box(35.082,-4.681,13.418,3.703,.344,8.042,'Ink')
    for j in range(6):
        box(33.392+j*.68,-4.957,13.492,.164,.409,8.287,'Paint')
    for k in range(10):
        box(35.092,-4.924,9.36+k*.902,3.561,.385,.097,'Rose')
    box(35.063,-4.298,17.621,4.86,2.511,.391,'Paint')
    box(43.526,-5.967,1.342,5.97,.379,3.272,'Jade')
    box(43.526,-6.26,3.016,6.18,1.144,.291,'Paint')
    box(48.103,-16.3,1.419,1.917,1.937,3.192,'Shutter')
    box(47.823,-16.236,3.047,2.871,2.369,.321,'Paint')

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
