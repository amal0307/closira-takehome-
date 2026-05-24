import { createBottomTabNavigator } from "@react-navigation/bottom-tabs";
import { Ionicons } from "@expo/vector-icons";
import { Text, View } from "react-native";

import { DashboardScreen } from "../screens/DashboardScreen";
import { LeadsScreen } from "../screens/LeadsScreen";
import { EscalationsScreen } from "../screens/EscalationsScreen";
import { FollowUpsScreen } from "../screens/FollowUpsScreen";
import type { TabParamList } from "./types";
import { colors } from "../theme/tokens";

const Tab = createBottomTabNavigator<TabParamList>();

function TabItem({
    name,
    icon,
    focused,
}: {
    name: string;
    icon: keyof typeof Ionicons.glyphMap;
    focused: boolean;
}) {
    const color = focused ? colors.brand : colors.ink500;
    return (
        <View style={{ alignItems: "center", justifyContent: "center", width: 80 }}>
            <Ionicons name={icon} size={22} color={color} />
            <Text
                style={{
                    fontSize: 11,
                    fontWeight: "600",
                    color,
                    marginTop: 4,
                }}
                numberOfLines={1}
            >
                {name}
            </Text>
        </View>
    );
}

export function TabNavigator() {
    return (
        <Tab.Navigator
            screenOptions={{
                headerShown: false,
                tabBarShowLabel: false,
                tabBarStyle: {
                    borderTopColor: colors.ink100,
                    backgroundColor: "#ffffff",
                    height: 90,
                    paddingTop: 12,
                    paddingBottom: 20,
                },
            }}
        >
            <Tab.Screen
                name="Home"
                component={DashboardScreen}
                options={{
                    tabBarIcon: ({ focused }) => (
                        <TabItem name="Home" icon="home-outline" focused={focused} />
                    ),
                }}
            />
            <Tab.Screen
                name="Leads"
                component={LeadsScreen}
                options={{
                    tabBarIcon: ({ focused }) => (
                        <TabItem name="Leads" icon="people-outline" focused={focused} />
                    ),
                }}
            />
            <Tab.Screen
                name="Escalations"
                component={EscalationsScreen}
                options={{
                    tabBarIcon: ({ focused }) => (
                        <TabItem name="Escalations" icon="flag-outline" focused={focused} />
                    ),
                }}
            />
            <Tab.Screen
                name="FollowUps"
                component={FollowUpsScreen}
                options={{
                    tabBarIcon: ({ focused }) => (
                        <TabItem name="Follow-ups" icon="time-outline" focused={focused} />
                    ),
                }}
            />
        </Tab.Navigator>
    );
}