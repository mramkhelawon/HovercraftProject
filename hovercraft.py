

# --- HOVERCRAFT & ARM CONTROL SYSTEM ---

from gpiozero import Servo, OutputDevice
from time import sleep

# --- HOVERCRAFT PINS ---
PIN_MAIN_LIFT = 17
PIN_LEFT_MOTOR = 27
PIN_RIGHT_MOTOR = 22

# --- ARM PINS ---
PIN_BASE = 18
PIN_ARM_LOWER = 23
PIN_ARM_UPPER = 24

# --- PCA9685 ELECTROMAGNET SETUP ---
from adafruit_pca9685 import PCA9685
import board
import busio

# I2C + PCA9685 setup
i2c = busio.I2C(board.SCL, board.SDA)
pca = PCA9685(i2c)
pca.frequency = 1000  # good for MOSFET switching

EM_CHANNEL = 15  # PCA9685 channel for electromagnet

def electromagnet_on():
    pca.channels[EM_CHANNEL].duty_cycle = 0xFFFF  # FULL POWER

def electromagnet_off():
    pca.channels[EM_CHANNEL].duty_cycle = 0x0000  # OFF


print("Initialising components...")
main_lift = Servo(PIN_MAIN_LIFT)
left_motor = Servo(PIN_LEFT_MOTOR)
right_motor = Servo(PIN_RIGHT_MOTOR)

base = Servo(PIN_BASE, min_pulse_width=0.5/1000, max_pulse_width=2.5/1000)
arm_lower = Servo(PIN_ARM_LOWER, min_pulse_width=0.5/1000, max_pulse_width=2.5/1000)
arm_upper = Servo(PIN_ARM_UPPER, min_pulse_width=0.5/1000, max_pulse_width=2.5/1000)

# Arm positions
pos_base = 0.0
pos_lower = 0.0
pos_upper = 0.0
step = 0.3


def setup():
    print("Arming ESCs (sending 0% throttle)...")
    main_lift.min()
    left_motor.min()
    right_motor.min()

    print("Centering robot arm...")
    base.value = 0.0
    arm_lower.value = 0.0
    arm_upper.value = 0.0

    sleep(4)
    print("System Ready!")


def stop_all():
    main_lift.min()
    left_motor.min()
    right_motor.min()
    electromagnet_off()
    print("All systems stopped safely.")


def main():
    setup()
    lift_is_on = False

    global pos_base, pos_lower, pos_upper

    print("\n=== CONTROLS ===")
    print("m - Toggle Lift")
    print("w - Forward")
    print("s - Stop")
    print("a - Left")
    print("d - Right")
    print("u - Base Left")
    print("j - Base Right")
    print("i - Lower Arm Up")
    print("k - Lower Arm Down")
    print("o - Upper Arm Up")
    print("l - Upper Arm Down")
    print("e - Electromagnet ON")
    print("r - Electromagnet OFF")
    print("t - reset to 0 values")
    print("q - Quit")

    try:
        while True:
            cmd = input("\nCommand: ").strip().lower()

            if cmd == 'q':
                stop_all()
                break

            # Hovercraft movement
            elif cmd == 'm':
                lift_is_on = not lift_is_on
                if lift_is_on:
                    main_lift.value = 0.0
                    print("LIFT ON")
                else:
                    main_lift.min()
                    print("LIFT OFF")

            elif cmd == 'w':
                left_motor.value = 0.0
                right_motor.value = 0.0
                print("Forward")

            elif cmd == 's':
                left_motor.min()
                right_motor.min()
                print("Stopped")

            elif cmd == 'a':
                left_motor.min()
                right_motor.value = 0.0
                print("Turning Left")

            elif cmd == 'd':
                left_motor.value = 0.0
                right_motor.min()
                print("Turning Right")

            # Arm base rotation
            elif cmd == 'u':
                pos_base = max(-1.0, pos_base - step)
                base.value = pos_base
                print("Base:", pos_base)

            elif cmd == 'j':
                pos_base = min(1.0, pos_base + step)
                base.value = pos_base
                print("Base:", pos_base)

            # Lower arm
            elif cmd == 'i':
                pos_lower = min(1.0, pos_lower + step)
                arm_lower.value = pos_lower
                print("Lower:", pos_lower)

            elif cmd == 'k':
                pos_lower = max(-1.0, pos_lower - step)
                arm_lower.value = pos_lower
                print("Lower:", pos_lower)

            # Upper arm
            elif cmd == 'o':
                pos_upper = min(1.0, pos_upper + step)
                arm_upper.value = pos_upper
                print("Upper:", pos_upper)

            elif cmd == 'l':
                pos_upper = max(-1.0, pos_upper - step)
                arm_upper.value = pos_upper
                print("Upper:", pos_upper)

            # Electromagnet
            elif cmd == 'e':
                electromagnet_on()
                print("Electromagnet ON")

            elif cmd == 'r':
                electromagnet_off()
                print("Electromagnet OFF")

            elif cmd == 't':
                pos_base = 0.0
                pos_lower = 0.0
                pos_upper = 0.0

                base.value = 0.0
                arm_lower.value = 0.0
                arm_upper.value = 0.0

                print("Resetting to 0")

            else:
                print("Unknown command.")

    except KeyboardInterrupt:
        print("\nEmergency Stop!")
        stop_all()


if __name__ == "__main__":
    main()
