# Recording Setup Diagram

## Physical Layout

```
                    CAMERA VIEW
    ╔═══════════════════════════════════════╗
    ║                                       ║
    ║         [Position 2]                  ║
    ║              ▢                        ║
    ║                                       ║
    ║  [Position 1]      [Position 3]      ║
    ║       ▢                 ▢             ║
    ║                                       ║
    ║         [PICKUP]                      ║
    ║            🍾                         ║
    ║                                       ║
    ║  [Position 4]      [Position 5]      ║
    ║       ▢                 ▢             ║
    ║                                       ║
    ║           🤖 ROBOT                    ║
    ║         (Home Pos)                    ║
    ╚═══════════════════════════════════════╝
```

## Motion Flow (Per Episode)

### Position 1 Example:
```
1. START
   🤖 (Home) ──────────────────┐
                               │
2. APPROACH & PICKUP           │
   🤖 → 🍾 (Pickup Location)   │
                               │
3. LIFT & MOVE                 │
   🤖🍾 ─────────────────────┐ │
                             │ │
4. DELIVER TO POSITION 1     │ │
   🤖🍾 → ▢ (Position 1)     │ │
                             │ │
5. PLACE & RELEASE           │ │
   🤖  ▢🍾 (Bottle at Pos 1) │ │
                             │ │
6. RETURN HOME               │ │
   🤖 ←─────────────────────┘ │
   (Back to Home)             │
                              │
7. RESET FOR NEXT EPISODE     │
   Place bottle back at 🍾 ←──┘
```

## Complete Sequence Detail

### Episode Flow:

```
┌─────────────────────────────────────────────────┐
│ EPISODE START                                   │
│                                                 │
│ 1. Robot at HOME position                      │
│    Bottle at PICKUP location                   │
│    Gripper OPEN                                 │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ APPROACH PHASE                                  │
│                                                 │
│ - Move arm toward pickup location              │
│ - Position gripper above bottle                │
│ - Lower to grasp height                        │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ PICKUP PHASE                                    │
│                                                 │
│ - Close gripper around bottle                  │
│ - Verify grasp                                 │
│ - Lift bottle safely (5-10cm)                  │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ TRANSPORT PHASE                                 │
│                                                 │
│ - Move to target position (1, 2, 3, 4, or 5)  │
│ - Keep bottle level and stable                 │
│ - Avoid obstacles                              │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ PLACEMENT PHASE                                 │
│                                                 │
│ - Position above target location               │
│ - Lower bottle gently                          │
│ - Place on surface                             │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ RELEASE PHASE                                   │
│                                                 │
│ - Open gripper                                 │
│ - Lift gripper away from bottle               │
│ - Bottle remains at position                   │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ RETURN PHASE                                    │
│                                                 │
│ - Move back to HOME position                   │
│ - Gripper OPEN                                 │
│ - Ready for next episode                       │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ EPISODE END                                     │
│                                                 │
│ Manually reset:                                │
│ - Pick up bottle from position                 │
│ - Place back at PICKUP location                │
│ - Start next episode                           │
└─────────────────────────────────────────────────┘
```

## Key Points

### 1. Consistent Pickup Location
- **SAME** pickup location for ALL episodes
- Mark with tape for consistency
- Easy to reach from home position
- Clearly visible to camera

### 2. Different Delivery Positions
- 5 distinct positions
- Each position gets 30 episodes
- Position 1: 30 episodes (pickup → deliver to pos 1 → return)
- Position 2: 30 episodes (pickup → deliver to pos 2 → return)
- Position 3: 30 episodes (pickup → deliver to pos 3 → return)
- Position 4: 30 episodes (pickup → deliver to pos 4 → return)
- Position 5: 30 episodes (pickup → deliver to pos 5 → return)

### 3. Complete Motion
Each episode is a **complete demonstration**:
- Not just "pickup"
- Not just "move to position"
- **FULL SEQUENCE**: pickup → deliver → return

### 4. Why This Works Better

**Integrated Approach:**
```
Policy 1: Pickup → Deliver to Position 1 → Return
Policy 2: Pickup → Deliver to Position 2 → Return
Policy 3: Pickup → Deliver to Position 3 → Return
Policy 4: Pickup → Deliver to Position 4 → Return
Policy 5: Pickup → Deliver to Position 5 → Return
```

**NOT Separate Approach:**
```
❌ Pickup Policy: Just pickup
❌ Position 1 Policy: Just move to position 1
❌ Position 2 Policy: Just move to position 2
...
```

## Recording Tips

### Consistency
- Same pickup location every time
- Same home position every time
- Similar motion speed
- Smooth movements

### Variation
- Slight variations in approach angle (helps generalization)
- Small differences in placement (within target area)
- Natural human motion (not robotic)

### Quality
- Complete every motion
- Don't rush
- Verify grasp before lifting
- Gentle placement

## Example Timeline (Position 1)

```
Episode 1:  [0:00] Start → Pickup → Deliver Pos 1 → Return [0:45]
            [0:45] Reset bottle to pickup location
            
Episode 2:  [1:00] Start → Pickup → Deliver Pos 1 → Return [1:45]
            [1:45] Reset bottle to pickup location
            
Episode 3:  [2:00] Start → Pickup → Deliver Pos 1 → Return [2:45]
            ...
            
Episode 30: [29:00] Start → Pickup → Deliver Pos 1 → Return [29:45]

Total time: ~30-45 minutes per position (30 episodes)
```

## Physical Setup Recommendations

### Pickup Location
- Center-front of robot
- 20-30cm from robot base
- Height: Table surface
- Marked with tape cross

### Delivery Positions
```
Position 1: Front-Left   (30cm left, 40cm forward)
Position 2: Front-Center (0cm left, 50cm forward)
Position 3: Front-Right  (30cm right, 40cm forward)
Position 4: Side-Left    (40cm left, 20cm forward)
Position 5: Side-Right   (40cm right, 20cm forward)
```

Adjust based on your robot's workspace!

## Camera Setup

- Mount camera above/behind robot
- Ensure full view of:
  - Pickup location
  - All 5 delivery positions
  - Robot's full range of motion
- Good lighting
- Stable mount (no shaking)

## Ready to Record!

1. ✅ Set up physical layout
2. ✅ Mark pickup location
3. ✅ Mark 5 delivery positions
4. ✅ Test camera view
5. ✅ Practice one complete motion
6. ✅ Start recording Position 1!

