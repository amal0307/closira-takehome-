import { useMemo, useState } from "react";
import { ScrollView, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { useNavigation } from "@react-navigation/native";
import type { NativeStackNavigationProp } from "@react-navigation/native-stack";

import { ScreenHeader } from "../components/ScreenHeader";
import { EscalationCard } from "../components/EscalationCard";
import { EmptyState } from "../components/EmptyState";
import { getEscalations } from "../utils/data";
import type { RootStackParamList } from "../navigation/types";

const URGENCY_RANK = { high: 0, medium: 1, low: 2 } as const;

export function EscalationsScreen() {
    const navigation =
        useNavigation<NativeStackNavigationProp<RootStackParamList>>();
    const [resolved, setResolved] = useState<Set<string>>(new Set());

    const escalations = useMemo(() => {
        return getEscalations()
            .filter((e) => !resolved.has(e.id))
            .sort((a, b) => {
                const rank = URGENCY_RANK[a.urgency] - URGENCY_RANK[b.urgency];
                if (rank !== 0) return rank;
                return (
                    new Date(b.received_at).getTime() -
                    new Date(a.received_at).getTime()
                );
            });
    }, [resolved]);

    const handleResolve = (id: string) => {
        setResolved((prev) => new Set([...prev, id]));
    };

    const highCount = escalations.filter((e) => e.urgency === "high").length;
    const subtitle =
        escalations.length === 0
            ? "All clear"
            : `${escalations.length} open • ${highCount} high priority`;

    return (
        <SafeAreaView className="flex-1 bg-ink-50" edges={["top"]}>
            <ScreenHeader title="Escalations" subtitle={subtitle} />

            <ScrollView
                className="flex-1 px-5"
                showsVerticalScrollIndicator={false}
                contentContainerStyle={{ paddingBottom: 24 }}
            >
                {escalations.length === 0 ? (
                    <EmptyState
                        icon="checkmark-circle-outline"
                        title="No open escalations"
                        description="Everything is handled. Great work!"
                    />
                ) : (
                    <View>
                        {escalations.map((escalation) => (
                            <EscalationCard
                                key={escalation.id}
                                escalation={escalation}
                                onPress={() =>
                                    navigation.navigate("ConversationDetail", {
                                        enquiryId: escalation.id,
                                    })
                                }
                                onResolve={() => handleResolve(escalation.id)}
                            />
                        ))}
                    </View>
                )}
            </ScrollView>
        </SafeAreaView>
    );
}