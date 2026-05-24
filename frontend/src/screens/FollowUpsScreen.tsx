import { useMemo, useState } from "react";
import { ScrollView } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { useNavigation } from "@react-navigation/native";
import type { NativeStackNavigationProp } from "@react-navigation/native-stack";

import { ScreenHeader } from "../components/ScreenHeader";
import { FollowUpCard } from "../components/FollowUpCard";
import { EmptyState } from "../components/EmptyState";
import { getPendingFollowUps } from "../utils/data";
import type { RootStackParamList } from "../navigation/types";

export function FollowUpsScreen() {
    const navigation =
        useNavigation<NativeStackNavigationProp<RootStackParamList>>();
    const [done, setDone] = useState<Set<string>>(new Set());

    const followUps = useMemo(
        () => getPendingFollowUps().filter((f) => !done.has(f.id)),
        [done]
    );

    const subtitle =
        followUps.length === 0
            ? "All caught up"
            : `${followUps.length} pending`;

    return (
        <SafeAreaView className="flex-1 bg-ink-50" edges={["top"]}>
            <ScreenHeader title="Follow-ups" subtitle={subtitle} />

            <ScrollView
                className="flex-1 px-5"
                showsVerticalScrollIndicator={false}
                contentContainerStyle={{ paddingBottom: 24 }}
            >
                {followUps.length === 0 ? (
                    <EmptyState
                        icon="checkmark-circle-outline"
                        title="You're all caught up"
                        description="No follow-ups scheduled right now. They'll appear here when you create one."
                    />
                ) : (
                    followUps.map((fup) => (
                        <FollowUpCard
                            key={fup.id}
                            followUp={fup}
                            onPress={() =>
                                navigation.navigate("ConversationDetail", {
                                    enquiryId: fup.enquiry_id,
                                })
                            }
                            onMarkDone={() => setDone((prev) => new Set([...prev, fup.id]))}
                        />
                    ))
                )}
            </ScrollView>
        </SafeAreaView>
    );
}